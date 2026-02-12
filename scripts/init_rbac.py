import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.models.auth import Role, Permission, RolePermission

def init_rbac():
    db = SessionLocal()
    
    try:
        print(" Initializing RBAC system...\n")
        
        admin_role = db.query(Role).filter(Role.roleName == "admin").first()
        if not admin_role:
            print(" Admin role not found! Run scripts/create_admin.py first")
            return
        print(f"Admin role found (ID: {admin_role.id})")
        
        user_role = db.query(Role).filter(Role.roleName == "user").first()
        if not user_role:
            user_role = Role(
                roleName="user",
                description="Regular customer with full access",
                isSystemRole=True,
                createdByAdminId=1
            )
            db.add(user_role)
            db.commit()
            db.refresh(user_role)
            print(f"User role created (ID: {user_role.id})")
        else:
            print(f" User role found (ID: {user_role.id})")
        
        all_permissions = [
            ("users:read", "Users", "View own profile"),
            ("users:update", "Users", "Update own profile"),
            ("users:delete", "Users", "Delete users"),
            ("users:create", "Users", "Create new users"),
            ("vehicles:read", "Vehicles", "View available vehicles"),
            ("vehicles:search", "Vehicles", "Search and filter vehicles"),
            ("vehicles:create", "Vehicles", "Add new vehicles"),
            ("vehicles:update", "Vehicles", "Update vehicle details"),
            ("vehicles:delete", "Vehicles", "Delete vehicles"),
            ("bookings:create", "Bookings", "Create new bookings"),
            ("bookings:read", "Bookings", "View own bookings"),
            ("bookings:cancel", "Bookings", "Cancel own bookings"),
            ("bookings:extend", "Bookings", "Extend booking duration"),
            ("bookings:manage", "Bookings", "Manage all bookings"),
            ("payments:create", "Payments", "Make payments"),
            ("payments:read", "Payments", "View payment history"),
            ("payments:refund", "Payments", "Process refunds"),
            ("loyalty:read", "Loyalty", "View loyalty points"),
            ("loyalty:redeem", "Loyalty", "Redeem loyalty points"),
            ("loyalty:manage", "Loyalty", "Manage loyalty program"),
            ("offers:read", "Offers", "View available offers"),
            ("offers:apply", "Offers", "Apply offers to bookings"),
            ("offers:create", "Offers", "Create new offers"),
            ("offers:manage", "Offers", "Manage all offers"),
            ("reviews:create", "Reviews", "Write vehicle reviews"),
            ("reviews:read", "Reviews", "View reviews"),
            ("reviews:delete", "Reviews", "Delete reviews"),
            ("rbac:manage", "RBAC", "Manage roles and permissions"),
            ("admin:manage", "Admin", "Manage admin accounts"),
        ]
        
        user_permissions = [
            "users:read", "users:update",
            "vehicles:read", "vehicles:search",
            "bookings:create", "bookings:read", "bookings:cancel", "bookings:extend",
            "payments:create", "payments:read",
            "loyalty:read", "loyalty:redeem",
            "offers:read", "offers:apply",
            "reviews:create", "reviews:read"
        ]
        
        print(f"\nCreating {len(all_permissions)} permissions...\n")
        
        permission_map = {}
        for perm_name, module, desc in all_permissions:
            existing = db.query(Permission).filter(Permission.permissionName == perm_name).first()
            if not existing:
                perm = Permission(
                    permissionName=perm_name,
                    module=module,
                    description=desc
                )
                db.add(perm)
                db.commit()
                db.refresh(perm)
                permission_map[perm_name] = perm.id
                print(f"Permission created: {perm_name} (ID: {perm.id})")
            else:
                permission_map[perm_name] = existing.id
                print(f"  Permission exists: {perm_name} (ID: {existing.id})")
        
        print(f"\nAssigning ALL permissions to admin role...\n")
        
        admin_assigned = 0
        for perm_name in permission_map.keys():
            perm_id = permission_map[perm_name]
            existing = db.query(RolePermission).filter(
                RolePermission.roleId == admin_role.id,
                RolePermission.permissionId == perm_id
            ).first()
            
            if not existing:
                role_perm = RolePermission(
                    roleId=admin_role.id,
                    permissionId=perm_id,
                    createdByAdminId=1
                )
                db.add(role_perm)
                db.commit()
                admin_assigned += 1
                print(f" Admin: {perm_name}")
        
        print(f"\nAssigning USER permissions to user role...\n")
        
        user_assigned = 0
        for perm_name in user_permissions:
            perm_id = permission_map[perm_name]
            existing = db.query(RolePermission).filter(
                RolePermission.roleId == user_role.id,
                RolePermission.permissionId == perm_id
            ).first()
            
            if not existing:
                role_perm = RolePermission(
                    roleId=user_role.id,
                    permissionId=perm_id,
                    createdByAdminId=1
                )
                db.add(role_perm)
                db.commit()
                user_assigned += 1
                print(f"User: {perm_name}")
        
        print("\n" + "="*60)
        print("RBAC INITIALIZATION COMPLETE!")
        print("="*60)
        print(f"Admin role: {len(permission_map)} permissions (FULL ACCESS)")
        print(f"User role: {len(user_permissions)} permissions")
        print(f"System ready!\n")
        
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_rbac()