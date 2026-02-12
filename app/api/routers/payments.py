from fastapi import APIRouter, Depends, Query, HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional
from decimal import Decimal
import grpc
from app.core.database import get_db
from app.core.security import require_admin, require_user, get_current_account
from app.models.users import User, Admin
from app.schemas.payments import (
    PaymentCreate, PaymentUpdate, PaymentResponse,
    PaymentConfirmRequest, PaymentFailRequest,
    RefundRequest, PaginatedPaymentsResponse,
    PaymentStatisticsResponse, PaymentStatusEnum,
    PendingRefundsResponse,RefundListItem,BookingBalanceResponse,PaymentTypeEnum
)
from dateutil import parser
from app.grpc.generated import payment_pb2, payment_pb2_grpc
from typing import List
import datetime


router = APIRouter()

# gRPC server address
GRPC_SERVER = 'localhost:50051'


def get_grpc_stub():
    """Get gRPC client stub"""
    channel = grpc.insecure_channel(GRPC_SERVER)
    return payment_pb2_grpc.PaymentServiceStub(channel)


def proto_to_payment_response(proto: payment_pb2.PaymentResponse) -> PaymentResponse:
    """Convert protobuf PaymentResponse to Pydantic PaymentResponse"""
    return PaymentResponse(
        id=proto.id,
        paymentId=proto.paymentId,
        bookingId=proto.bookingId,
        userId=proto.userId,
        amount=Decimal(str(proto.amount)),
        currency=proto.currency,
        paymentMethod=proto.paymentMethod,
        paymentGateway=proto.paymentGateway or None,
        merchantTransactionId=proto.merchantTransactionId or None,
        transactionId=proto.transactionId or None,
        paymentStatus=proto.paymentStatus,
        paymentDate=proto.paymentDate or None,
        refundAmount=Decimal(str(proto.refundAmount)),
        refundDate=proto.refundDate or None,
        refundReason=proto.refundReason or None,
        
        paymentType=proto.paymentType if hasattr(proto, 'paymentType') and proto.paymentType else "initial",
        relatedActionId=proto.relatedActionId if hasattr(proto, 'relatedActionId') and proto.relatedActionId else None,
        description=proto.description if hasattr(proto, 'description') and proto.description else None,
        depositAmount=Decimal(str(proto.depositAmount)) if hasattr(proto, 'depositAmount') else Decimal('0'),
        rentalAmount=Decimal(str(proto.rentalAmount)) if hasattr(proto, 'rentalAmount') else Decimal('0'),
        
        createdAt=proto.createdAt,
        updatedAt=proto.updatedAt
    )


# ========== PAYMENT CRUD ==========

@router.post("/", response_model=PaymentResponse, status_code=201)
def create_payment(
    data: PaymentCreate,
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """User/Admin: Create payment record for booking"""
    
    print(f" Router received PaymentCreate:")
    print(f"   Booking ID: {data.bookingId}")
    print(f"   Payment Type: {data.paymentType}")
    print(f"   Amount: {data.amount}")
    
    if isinstance(account, User):
        data.userId = account.id
    
    stub = get_grpc_stub()
    
    request = payment_pb2.CreatePaymentRequest(
        bookingId=data.bookingId,
        userId=data.userId,
        amount=float(data.amount),
        currency=data.currency,
        paymentMethod=data.paymentMethod,
        paymentGateway=data.paymentGateway or "",
        currentUserId=account.id,
        
        # ✅ ENSURE these are passed to gRPC
        paymentType=data.paymentType.value,  # ← Make sure this is set
        relatedActionId=data.relatedActionId if data.relatedActionId else 0,
        description=data.description or "",
        depositAmount=float(data.depositAmount),
        rentalAmount=float(data.rentalAmount)
    )
    
    if data.merchantTransactionId:
        request.merchantTransactionId = data.merchantTransactionId
    
    print(f"🔍 Sending to gRPC:")
    print(f"   Payment Type: {request.paymentType}")
    
    try:
        response = stub.CreatePayment(request)
        return proto_to_payment_response(response)
    except grpc.RpcError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e.details())
        )
    

@router.get("/", response_model=PaginatedPaymentsResponse)
def list_payments(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    user_id: Optional[int] = Query(None, description="Filter by user ID (admin only)"),
    booking_id: Optional[str] = Query(None, description="Filter by booking ID"),
    payment_status: Optional[PaymentStatusEnum] = Query(None, description="Filter by payment status"),
    payment_gateway: Optional[str] = Query(None, description="Filter by payment gateway"),
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """User/Admin: List payments with filters and pagination"""
    is_admin = isinstance(account, Admin)
    current_user_id = account.id if isinstance(account, User) else None
    
    stub = get_grpc_stub()
    
    request = payment_pb2.ListPaymentsRequest(
        page=page,
        pageSize=page_size,
        isAdmin=is_admin
    )
    
    if user_id:
        request.userId = user_id
    if booking_id:
        request.bookingId = booking_id
    if payment_status:
        request.paymentStatus = payment_status.value
    if payment_gateway:
        request.paymentGateway = payment_gateway
    if current_user_id:
        request.currentUserId = current_user_id
    
    try:
        response = stub.ListPayments(request)
        payments = [proto_to_payment_response(p) for p in response.payments]
        
        return PaginatedPaymentsResponse(
            total=response.total,
            page=response.page,
            page_size=response.pageSize,
            total_pages=response.totalPages,
            payments=payments
        )
    except grpc.RpcError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e.details())
        )


@router.get("/my-payments", response_model=PaginatedPaymentsResponse)
def get_my_payments(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    payment_status: Optional[PaymentStatusEnum] = Query(None, description="Filter by payment status"),
    user = Depends(require_user),
    db: Session = Depends(get_db)
):
    """User: Get all MY payments"""
    stub = get_grpc_stub()
    
    request = payment_pb2.ListPaymentsRequest(
        page=page,
        pageSize=page_size,
        userId=user.id,
        currentUserId=user.id,
        isAdmin=False
    )
    
    if payment_status:
        request.paymentStatus = payment_status.value
    
    try:
        response = stub.ListPayments(request)
        payments = [proto_to_payment_response(p) for p in response.payments]
        
        return PaginatedPaymentsResponse(
            total=response.total,
            page=response.page,
            page_size=response.pageSize,
            total_pages=response.totalPages,
            payments=payments
        )
    except grpc.RpcError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e.details())
        )


@router.get("/{payment_id}", response_model=PaymentResponse)
def get_payment(
    payment_id: int,
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """User/Admin: Get payment details by ID"""
    is_admin = isinstance(account, Admin)
    user_id = account.id if isinstance(account, User) else None
    
    stub = get_grpc_stub()
    
    request = payment_pb2.GetPaymentRequest(
        paymentId=payment_id,
        isAdmin=is_admin
    )
    
    if user_id:
        request.userId = user_id
    
    try:
        response = stub.GetPayment(request)
        return proto_to_payment_response(response)
    except grpc.RpcError as e:
        if e.code() == grpc.StatusCode.PERMISSION_DENIED:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=str(e.details())
            )
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e.details())
        )


@router.get("/booking/{booking_id}/payment", response_model=PaymentResponse)
def get_booking_payment(
    booking_id: str,
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """User/Admin: Get payment for a specific booking"""
    is_admin = isinstance(account, Admin)
    user_id = account.id if isinstance(account, User) else None
    
    stub = get_grpc_stub()
    
    request = payment_pb2.GetBookingPaymentRequest(
        bookingId=booking_id,
        isAdmin=is_admin
    )
    
    if user_id:
        request.userId = user_id
    
    try:
        response = stub.GetBookingPayment(request)
        return proto_to_payment_response(response)
    except grpc.RpcError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e.details())
        )


# ========== PAYMENT GATEWAY CALLBACKS ==========

@router.post("/confirm", response_model=PaymentResponse)
def confirm_payment(
    data: PaymentConfirmRequest,
    db: Session = Depends(get_db)
):
    """Public/System: Confirm payment (gateway callback)"""
    stub = get_grpc_stub()
    
    request = payment_pb2.ConfirmPaymentRequest(
        paymentId=data.paymentId,
        transactionId=data.transactionId
    )
    
    try:
        response = stub.ConfirmPayment(request)
        return proto_to_payment_response(response)
    except grpc.RpcError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e.details())
        )


@router.post("/fail", response_model=PaymentResponse)
def fail_payment(
    data: PaymentFailRequest,
    db: Session = Depends(get_db)
):
    """Public/System: Mark payment as failed (gateway callback)"""
    stub = get_grpc_stub()
    
    request = payment_pb2.FailPaymentRequest(
        paymentId=data.paymentId
    )
    
    if data.reason:
        request.reason = data.reason
    
    try:
        response = stub.FailPayment(request)
        return proto_to_payment_response(response)
    except grpc.RpcError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e.details())
        )


# ========== REFUND ==========

@router.post("/{payment_id}/refund", response_model=PaymentResponse)
def approve_refund(
    payment_id: int,
    data: RefundRequest,
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin: Approve and process refund
    
    UNIFIED refund processing for:
    - Cancellation refunds
    - Deposit refunds
    - Adjustment refunds
    
    This endpoint now handles approval of pending refund payments
    """
    stub = get_grpc_stub()
    
    request = payment_pb2.RefundRequest(
        paymentId=payment_id,
        refundAmount=float(data.refundAmount),
        refundReason=data.refundReason
    )
    
    try:
        response = stub.ProcessRefund(request)
        return proto_to_payment_response(response)
    except grpc.RpcError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e.details())
        )


# ========== PAYMENT UPDATE ==========

@router.put("/{payment_id}", response_model=PaymentResponse)
def update_payment(
    payment_id: int,
    data: PaymentUpdate,
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Admin: Update payment details"""
    stub = get_grpc_stub()
    
    request = payment_pb2.UpdatePaymentRequest(
        paymentId=payment_id
    )
    
    if data.paymentStatus:
        request.paymentStatus = data.paymentStatus.value
    if data.transactionId:
        request.transactionId = data.transactionId
    if data.refundAmount:
        request.refundAmount = float(data.refundAmount)
    if data.refundReason:
        request.refundReason = data.refundReason
    
    try:
        response = stub.UpdatePayment(request)
        return proto_to_payment_response(response)
    except grpc.RpcError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e.details())
        )


@router.patch("/{payment_id}/status", response_model=PaymentResponse)
def update_payment_status(
    payment_id: int,
    status_value: PaymentStatusEnum = Query(..., alias="status"),
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Admin: Manually update payment status"""
    stub = get_grpc_stub()
    
    request = payment_pb2.UpdatePaymentRequest(
        paymentId=payment_id,
        paymentStatus=status_value.value
    )
    
    try:
        response = stub.UpdatePayment(request)
        return proto_to_payment_response(response)
    except grpc.RpcError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e.details())
        )


# ========== STATISTICS ==========

@router.get("/statistics/overview", response_model=PaymentStatisticsResponse)
def get_payment_statistics(
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Admin: Get payment statistics overview"""
    stub = get_grpc_stub()
    
    try:
        response = stub.GetPaymentStatistics(payment_pb2.Empty())
        
        return PaymentStatisticsResponse(
            total_payments=response.totalPayments,
            paid_payments=response.paidPayments,
            pending_payments=response.pendingPayments,
            failed_payments=response.failedPayments,
            total_revenue=response.totalRevenue,
            total_refunds=response.totalRefunds,
            net_revenue=response.netRevenue
        )
    except grpc.RpcError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e.details())
        )


@router.get("/user/{user_id}/payments", response_model=PaginatedPaymentsResponse)
def get_user_payments(
    user_id: int,
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page"),
    payment_status: Optional[PaymentStatusEnum] = Query(None, description="Filter by payment status"),
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """Admin: Get all payments for a specific user"""
    stub = get_grpc_stub()
    
    request = payment_pb2.ListPaymentsRequest(
        page=page,
        pageSize=page_size,
        userId=user_id,
        isAdmin=True
    )
    
    if payment_status:
        request.paymentStatus = payment_status.value
    
    try:
        response = stub.ListPayments(request)
        payments = [proto_to_payment_response(p) for p in response.payments]
        
        return PaginatedPaymentsResponse(
            total=response.total,
            page=response.page,
            page_size=response.pageSize,
            total_pages=response.totalPages,
            payments=payments
        )
    except grpc.RpcError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e.details())
        )

@router.get("/booking/{booking_id}/payments", response_model=List[PaymentResponse])
def get_booking_payments(
    booking_id: str,
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Get ALL payments for a booking
    
    Returns:
    - Initial payment
    - Extension payments
    - Car change adjustments
    - Refunds
    - Deposit refunds
    """
    stub = get_grpc_stub()
    
    request = payment_pb2.GetBookingPaymentsRequest(
        bookingId=booking_id,
        isAdmin=isinstance(account, Admin)
    )
    
    if isinstance(account, User):
        request.userId = account.id
    
    try:
        response = stub.GetBookingPayments(request)
        payments = [proto_to_payment_response(p) for p in response.payments]
        return payments
    except grpc.RpcError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e.details())
        )
    
@router.get("/booking/{booking_id}/balance", response_model=BookingBalanceResponse)
def get_booking_balance(
    booking_id: str,
    account = Depends(get_current_account),
    db: Session = Depends(get_db)
):
    """
    User/Admin: Get payment balance summary for booking
    
    Shows:
    - Total amount due
    - Total paid
    - Total refunded
    - Balance remaining
    """
    stub = get_grpc_stub()
    
    request = payment_pb2.GetBookingBalanceRequest(
        bookingId=booking_id,
        isAdmin=isinstance(account, Admin)
    )
    
    if isinstance(account, User):
        request.userId = account.id
    
    try:
        response = stub.GetBookingBalance(request)
        payments = [proto_to_payment_response(p) for p in response.payments]
        
        return BookingBalanceResponse(
            bookingId=response.bookingId,
            totalAmount=Decimal(str(response.totalAmount)),
            totalPaid=Decimal(str(response.totalPaid)),
            totalRefunded=Decimal(str(response.totalRefunded)),
            balanceDue=Decimal(str(response.balanceDue)),
            payments=payments
        )
    except grpc.RpcError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e.details())
        )
@router.get("/refunds/pending", response_model=PendingRefundsResponse)
def get_pending_refunds(
    admin = Depends(require_admin),
    db: Session = Depends(get_db)
):
    """
    Admin: List all pending refunds for approval
    
    Consolidated endpoint for:
    - Cancellation refunds
    - Deposit refunds
    - Car change refunds
    """
    stub = get_grpc_stub()
    
    try:
        response = stub.GetPendingRefunds(payment_pb2.Empty())
        
        refunds = []
        for refund in response.refunds:
            try:
                created_at = parser.isoparse(refund.createdAt) if refund.createdAt else datetime.utcnow()
            except:
                created_at = datetime.utcnow()
            refunds.append(RefundListItem(
                paymentId=refund.paymentId,
                bookingId=refund.bookingId,
                userId=refund.userId,
                userName=refund.userName,
                refundAmount=Decimal(str(refund.refundAmount)),
                refundReason=refund.refundReason,
                paymentType=PaymentTypeEnum(refund.paymentType),
                status=refund.status,
                createdAt=created_at
            ))
        
        return PendingRefundsResponse(
            total=response.total,
            refunds=refunds
        )
    except grpc.RpcError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e.details())
        )
