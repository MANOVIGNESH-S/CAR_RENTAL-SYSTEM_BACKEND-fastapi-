--
-- PostgreSQL database dump
--

\restrict 7bAjvsefr6250lHK8xMosk5dSiBTDYaKgxprhs6UQnUC7JmPnGySYtmTe0dHFjK

-- Dumped from database version 17.6
-- Dumped by pg_dump version 17.6

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- Name: accounttypeenum; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.accounttypeenum AS ENUM (
    'user',
    'admin'
);


ALTER TYPE public.accounttypeenum OWNER TO postgres;

--
-- Name: adminstatusenum; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.adminstatusenum AS ENUM (
    'active',
    'suspended'
);


ALTER TYPE public.adminstatusenum OWNER TO postgres;

--
-- Name: bookingactionenum; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.bookingactionenum AS ENUM (
    'create',
    'update',
    'extend',
    'reschedule',
    'cancel',
    'complete'
);


ALTER TYPE public.bookingactionenum OWNER TO postgres;

--
-- Name: bookingstatusenum; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.bookingstatusenum AS ENUM (
    'pending',
    'confirmed',
    'cancelled',
    'completed',
    'in_progress'
);


ALTER TYPE public.bookingstatusenum OWNER TO postgres;

--
-- Name: discounttypeenum; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.discounttypeenum AS ENUM (
    'flat',
    'percentage'
);


ALTER TYPE public.discounttypeenum OWNER TO postgres;

--
-- Name: genderenum; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.genderenum AS ENUM (
    'male',
    'female',
    'other'
);


ALTER TYPE public.genderenum OWNER TO postgres;

--
-- Name: membershiplevelenum; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.membershiplevelenum AS ENUM (
    'bronze',
    'silver',
    'gold',
    'platinum'
);


ALTER TYPE public.membershiplevelenum OWNER TO postgres;

--
-- Name: paymentstatusenum; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.paymentstatusenum AS ENUM (
    'pending',
    'paid',
    'refunded',
    'failed'
);


ALTER TYPE public.paymentstatusenum OWNER TO postgres;

--
-- Name: pointstypeenum; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.pointstypeenum AS ENUM (
    'earned',
    'redeemed'
);


ALTER TYPE public.pointstypeenum OWNER TO postgres;

--
-- Name: referralstatusenum; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.referralstatusenum AS ENUM (
    'pending',
    'completed'
);


ALTER TYPE public.referralstatusenum OWNER TO postgres;

--
-- Name: registrationsourceenum; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.registrationsourceenum AS ENUM (
    'web',
    'mobile'
);


ALTER TYPE public.registrationsourceenum OWNER TO postgres;

--
-- Name: relationshipenum; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.relationshipenum AS ENUM (
    'family',
    'friend',
    'colleague'
);


ALTER TYPE public.relationshipenum OWNER TO postgres;

--
-- Name: userstatusenum; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.userstatusenum AS ENUM (
    'active',
    'inactive',
    'suspended'
);


ALTER TYPE public.userstatusenum OWNER TO postgres;

--
-- Name: vehiclecategoryenum; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.vehiclecategoryenum AS ENUM (
    'Economy',
    'Compact',
    'SUV',
    'Luxury'
);


ALTER TYPE public.vehiclecategoryenum OWNER TO postgres;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: additional_licenses; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.additional_licenses (
    id integer NOT NULL,
    "userId" integer NOT NULL,
    "licenseNumber" character varying(30) NOT NULL,
    "licenseExpiry" date NOT NULL,
    "holderName" character varying(100) NOT NULL,
    "relationType" public.relationshipenum NOT NULL,
    "phoneNumber" character varying(15) NOT NULL,
    "isVerified" boolean NOT NULL,
    "addedDate" timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.additional_licenses OWNER TO postgres;

--
-- Name: additional_licenses_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.additional_licenses_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.additional_licenses_id_seq OWNER TO postgres;

--
-- Name: additional_licenses_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.additional_licenses_id_seq OWNED BY public.additional_licenses.id;


--
-- Name: admins; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.admins (
    id integer NOT NULL,
    "roleId" integer NOT NULL,
    "adminName" character varying(100) NOT NULL,
    email character varying(100) NOT NULL,
    phone character varying(15) NOT NULL,
    password character varying(255) NOT NULL,
    status public.adminstatusenum NOT NULL,
    "lastLoginAt" timestamp with time zone,
    "createdAt" timestamp with time zone DEFAULT now() NOT NULL,
    "updatedAt" timestamp with time zone DEFAULT now()
);


ALTER TABLE public.admins OWNER TO postgres;

--
-- Name: admins_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.admins_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.admins_id_seq OWNER TO postgres;

--
-- Name: admins_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.admins_id_seq OWNED BY public.admins.id;


--
-- Name: booking_cancellations; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.booking_cancellations (
    id integer NOT NULL,
    "bookingId" character varying(50) NOT NULL,
    "cancellationReason" character varying(100) NOT NULL,
    "cancellationComments" text,
    "cancellationFee" numeric(10,2) NOT NULL,
    "refundAmount" numeric(10,2) NOT NULL,
    "cancelledAt" timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT check_cancellation_fee CHECK (("cancellationFee" >= (0)::numeric)),
    CONSTRAINT check_refund_amount CHECK (("refundAmount" >= (0)::numeric))
);


ALTER TABLE public.booking_cancellations OWNER TO postgres;

--
-- Name: booking_cancellations_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.booking_cancellations_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.booking_cancellations_id_seq OWNER TO postgres;

--
-- Name: booking_cancellations_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.booking_cancellations_id_seq OWNED BY public.booking_cancellations.id;


--
-- Name: booking_car_changes; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.booking_car_changes (
    id integer NOT NULL,
    "bookingId" character varying(50) NOT NULL,
    "previousCarId" integer NOT NULL,
    "newCarId" integer NOT NULL,
    "priceDifference" numeric(10,2) NOT NULL,
    reason character varying(200) NOT NULL,
    "changedAt" timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT check_car_change_different CHECK (("previousCarId" <> "newCarId"))
);


ALTER TABLE public.booking_car_changes OWNER TO postgres;

--
-- Name: booking_car_changes_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.booking_car_changes_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.booking_car_changes_id_seq OWNER TO postgres;

--
-- Name: booking_car_changes_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.booking_car_changes_id_seq OWNED BY public.booking_car_changes.id;


--
-- Name: booking_extensions; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.booking_extensions (
    id integer NOT NULL,
    "bookingId" character varying(50) NOT NULL,
    "previousEndDate" date NOT NULL,
    "newEndDate" date NOT NULL,
    "additionalDays" integer NOT NULL,
    "additionalCost" numeric(10,2) NOT NULL,
    "extendedAt" timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT check_extension_dates CHECK (("newEndDate" > "previousEndDate")),
    CONSTRAINT check_extension_days CHECK (("additionalDays" > 0))
);


ALTER TABLE public.booking_extensions OWNER TO postgres;

--
-- Name: booking_extensions_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.booking_extensions_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.booking_extensions_id_seq OWNER TO postgres;

--
-- Name: booking_extensions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.booking_extensions_id_seq OWNED BY public.booking_extensions.id;


--
-- Name: booking_history; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.booking_history (
    id integer NOT NULL,
    "bookingId" character varying(50) NOT NULL,
    action public.bookingactionenum NOT NULL,
    details text NOT NULL,
    "performedBy" integer NOT NULL,
    "timestamp" timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.booking_history OWNER TO postgres;

--
-- Name: booking_history_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.booking_history_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.booking_history_id_seq OWNER TO postgres;

--
-- Name: booking_history_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.booking_history_id_seq OWNED BY public.booking_history.id;


--
-- Name: booking_reschedules; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.booking_reschedules (
    id integer NOT NULL,
    "bookingId" character varying(50) NOT NULL,
    "previousStartDate" date NOT NULL,
    "previousEndDate" date NOT NULL,
    "newStartDate" date NOT NULL,
    "newEndDate" date NOT NULL,
    "priceDifference" numeric(10,2) NOT NULL,
    "rescheduledAt" timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT check_reschedule_dates CHECK (("newEndDate" >= "newStartDate"))
);


ALTER TABLE public.booking_reschedules OWNER TO postgres;

--
-- Name: booking_reschedules_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.booking_reschedules_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.booking_reschedules_id_seq OWNER TO postgres;

--
-- Name: booking_reschedules_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.booking_reschedules_id_seq OWNED BY public.booking_reschedules.id;


--
-- Name: bookings; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.bookings (
    id integer NOT NULL,
    "bookingId" character varying(50) NOT NULL,
    "userId" integer NOT NULL,
    "vehicleId" integer NOT NULL,
    "startDate" date NOT NULL,
    "endDate" date NOT NULL,
    "startTime" time without time zone NOT NULL,
    "endTime" time without time zone NOT NULL,
    "bookedDates" json NOT NULL,
    "pickupLocation" character varying(200) NOT NULL,
    "returnLocation" character varying(200) NOT NULL,
    "isHourlyRate" boolean NOT NULL,
    hours integer NOT NULL,
    days integer NOT NULL,
    "baseAmount" numeric(10,2) NOT NULL,
    "additionalServicesAmount" numeric(10,2) NOT NULL,
    "taxAmount" numeric(10,2) NOT NULL,
    "totalAmount" numeric(10,2) NOT NULL,
    "securityDeposit" numeric(10,2) NOT NULL,
    currency character varying(10) NOT NULL,
    status public.bookingstatusenum NOT NULL,
    "paymentStatus" public.paymentstatusenum NOT NULL,
    "specialInstructions" text,
    "assignedLicense" character varying(30),
    "bookingDate" timestamp with time zone DEFAULT now() NOT NULL,
    "lastModified" timestamp with time zone DEFAULT now(),
    CONSTRAINT check_booking_base_amount CHECK (("baseAmount" >= (0)::numeric)),
    CONSTRAINT check_booking_dates CHECK (("endDate" >= "startDate")),
    CONSTRAINT check_booking_total_amount CHECK (("totalAmount" >= (0)::numeric))
);


ALTER TABLE public.bookings OWNER TO postgres;

--
-- Name: bookings_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.bookings_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.bookings_id_seq OWNER TO postgres;

--
-- Name: bookings_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.bookings_id_seq OWNED BY public.bookings.id;


--
-- Name: loyalty_accounts; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.loyalty_accounts (
    id integer NOT NULL,
    "userId" integer NOT NULL,
    "currentPoints" integer NOT NULL,
    "totalEarned" integer NOT NULL,
    "totalRedeemed" integer NOT NULL,
    "membershipLevel" public.membershiplevelenum NOT NULL,
    "memberSince" timestamp with time zone DEFAULT now() NOT NULL,
    "referralCode" character varying(20) NOT NULL,
    "totalReferrals" integer NOT NULL,
    "lastUpdated" timestamp with time zone DEFAULT now(),
    CONSTRAINT check_current_points_non_negative CHECK (("currentPoints" >= 0)),
    CONSTRAINT check_earned_redeemed_balance CHECK (("totalEarned" >= "totalRedeemed"))
);


ALTER TABLE public.loyalty_accounts OWNER TO postgres;

--
-- Name: loyalty_accounts_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.loyalty_accounts_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.loyalty_accounts_id_seq OWNER TO postgres;

--
-- Name: loyalty_accounts_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.loyalty_accounts_id_seq OWNED BY public.loyalty_accounts.id;


--
-- Name: offers; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.offers (
    id integer NOT NULL,
    code character varying(30) NOT NULL,
    icon character varying(50),
    title character varying(100) NOT NULL,
    description text NOT NULL,
    "badgeText" character varying(100),
    "badgeColor" character varying(20),
    "discountType" public.discounttypeenum NOT NULL,
    "discountValue" numeric(10,2) NOT NULL,
    "minBookingAmount" numeric(10,2) NOT NULL,
    "maxDiscount" numeric(10,2),
    "validFrom" timestamp with time zone NOT NULL,
    "validTo" timestamp with time zone NOT NULL,
    "usageLimit" integer,
    "usedCount" integer NOT NULL,
    "isActive" boolean NOT NULL,
    "createdAt" timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT check_discount_value_positive CHECK (("discountValue" > (0)::numeric)),
    CONSTRAINT check_offer_validity CHECK (("validTo" > "validFrom")),
    CONSTRAINT check_usage_limit CHECK ((("usageLimit" IS NULL) OR ("usedCount" <= "usageLimit"))),
    CONSTRAINT check_used_count_non_negative CHECK (("usedCount" >= 0))
);


ALTER TABLE public.offers OWNER TO postgres;

--
-- Name: offers_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.offers_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.offers_id_seq OWNER TO postgres;

--
-- Name: offers_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.offers_id_seq OWNED BY public.offers.id;


--
-- Name: payments; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.payments (
    id integer NOT NULL,
    "paymentId" character varying(50) NOT NULL,
    "bookingId" character varying(50) NOT NULL,
    "userId" integer NOT NULL,
    amount numeric(10,2) NOT NULL,
    currency character varying(10) NOT NULL,
    "paymentMethod" character varying(30) NOT NULL,
    "paymentStatus" public.paymentstatusenum NOT NULL,
    "transactionId" character varying(100),
    "merchantTransactionId" character varying(100),
    "paymentGateway" character varying(50) NOT NULL,
    "paymentDate" timestamp with time zone,
    "refundAmount" numeric(10,2) NOT NULL,
    "refundDate" timestamp with time zone,
    "refundReason" text,
    "createdAt" timestamp with time zone DEFAULT now() NOT NULL,
    "updatedAt" timestamp with time zone DEFAULT now(),
    CONSTRAINT check_payment_amount_positive CHECK ((amount > (0)::numeric)),
    CONSTRAINT check_refund_amount CHECK (("refundAmount" >= (0)::numeric)),
    CONSTRAINT check_refund_not_exceed_amount CHECK (("refundAmount" <= amount))
);


ALTER TABLE public.payments OWNER TO postgres;

--
-- Name: payments_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.payments_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.payments_id_seq OWNER TO postgres;

--
-- Name: payments_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.payments_id_seq OWNED BY public.payments.id;


--
-- Name: permissions; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.permissions (
    id integer NOT NULL,
    "permissionName" character varying(100) NOT NULL,
    module character varying(50),
    description text,
    "createdAt" timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.permissions OWNER TO postgres;

--
-- Name: permissions_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.permissions_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.permissions_id_seq OWNER TO postgres;

--
-- Name: permissions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.permissions_id_seq OWNED BY public.permissions.id;


--
-- Name: points_transactions; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.points_transactions (
    id integer NOT NULL,
    "userId" integer NOT NULL,
    type public.pointstypeenum NOT NULL,
    points integer NOT NULL,
    reason character varying(200) NOT NULL,
    "relatedId" character varying(50),
    "transactionDate" timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT check_points_positive CHECK ((points > 0))
);


ALTER TABLE public.points_transactions OWNER TO postgres;

--
-- Name: points_transactions_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.points_transactions_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.points_transactions_id_seq OWNER TO postgres;

--
-- Name: points_transactions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.points_transactions_id_seq OWNED BY public.points_transactions.id;


--
-- Name: referrals; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.referrals (
    id integer NOT NULL,
    "referrerId" integer NOT NULL,
    "refereeEmail" character varying(100) NOT NULL,
    "referralCode" character varying(20) NOT NULL,
    "signupDate" timestamp with time zone,
    "firstBookingDate" timestamp with time zone,
    "pointsEarned" integer NOT NULL,
    status public.referralstatusenum NOT NULL,
    CONSTRAINT check_referral_points_non_negative CHECK (("pointsEarned" >= 0))
);


ALTER TABLE public.referrals OWNER TO postgres;

--
-- Name: referrals_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.referrals_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.referrals_id_seq OWNER TO postgres;

--
-- Name: referrals_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.referrals_id_seq OWNED BY public.referrals.id;


--
-- Name: refresh_tokens; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.refresh_tokens (
    id integer NOT NULL,
    "accountId" integer NOT NULL,
    "accountType" public.accounttypeenum NOT NULL,
    token text NOT NULL,
    jti uuid NOT NULL,
    "expiresAt" timestamp with time zone NOT NULL,
    "createdAt" timestamp with time zone DEFAULT now() NOT NULL,
    revoked boolean NOT NULL,
    "revokedAt" timestamp with time zone,
    "replacedBy" uuid,
    "ipAddress" character varying(45),
    "userAgent" text
);


ALTER TABLE public.refresh_tokens OWNER TO postgres;

--
-- Name: refresh_tokens_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.refresh_tokens_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.refresh_tokens_id_seq OWNER TO postgres;

--
-- Name: refresh_tokens_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.refresh_tokens_id_seq OWNED BY public.refresh_tokens.id;


--
-- Name: role_permissions; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.role_permissions (
    id integer NOT NULL,
    "roleId" integer NOT NULL,
    "permissionId" integer NOT NULL,
    "createdByAdminId" integer,
    "createdAt" timestamp with time zone DEFAULT now() NOT NULL
);


ALTER TABLE public.role_permissions OWNER TO postgres;

--
-- Name: role_permissions_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.role_permissions_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.role_permissions_id_seq OWNER TO postgres;

--
-- Name: role_permissions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.role_permissions_id_seq OWNED BY public.role_permissions.id;


--
-- Name: roles; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.roles (
    id integer NOT NULL,
    "roleName" character varying(50) NOT NULL,
    description text,
    "createdByAdminId" integer,
    "isSystemRole" boolean NOT NULL,
    "createdAt" timestamp with time zone DEFAULT now() NOT NULL,
    "updatedAt" timestamp with time zone DEFAULT now()
);


ALTER TABLE public.roles OWNER TO postgres;

--
-- Name: roles_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.roles_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.roles_id_seq OWNER TO postgres;

--
-- Name: roles_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.roles_id_seq OWNED BY public.roles.id;


--
-- Name: token_revocation; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.token_revocation (
    id integer NOT NULL,
    jti uuid NOT NULL,
    "accountId" integer NOT NULL,
    "accountType" public.accounttypeenum NOT NULL,
    reason character varying(255),
    "revokedAt" timestamp with time zone DEFAULT now() NOT NULL,
    "expiresAt" timestamp with time zone NOT NULL
);


ALTER TABLE public.token_revocation OWNER TO postgres;

--
-- Name: token_revocation_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.token_revocation_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.token_revocation_id_seq OWNER TO postgres;

--
-- Name: token_revocation_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.token_revocation_id_seq OWNED BY public.token_revocation.id;


--
-- Name: user_documents; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.user_documents (
    id integer NOT NULL,
    "userId" integer NOT NULL,
    "aadharNumber" character varying(20) NOT NULL,
    "panNumber" character varying(15),
    "licenseNumber" character varying(30) NOT NULL,
    "licenseExpiry" date NOT NULL,
    "licenseVerified" boolean NOT NULL,
    "aadharVerified" boolean NOT NULL,
    "panVerified" boolean NOT NULL,
    "lastModified" timestamp with time zone DEFAULT now()
);


ALTER TABLE public.user_documents OWNER TO postgres;

--
-- Name: user_documents_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.user_documents_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.user_documents_id_seq OWNER TO postgres;

--
-- Name: user_documents_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.user_documents_id_seq OWNED BY public.user_documents.id;


--
-- Name: user_offer_usage; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.user_offer_usage (
    id integer NOT NULL,
    "userId" integer NOT NULL,
    "offerId" integer NOT NULL,
    "bookingId" character varying(50) NOT NULL,
    "discountApplied" numeric(10,2) NOT NULL,
    "usedAt" timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT check_discount_applied_non_negative CHECK (("discountApplied" >= (0)::numeric))
);


ALTER TABLE public.user_offer_usage OWNER TO postgres;

--
-- Name: user_offer_usage_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.user_offer_usage_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.user_offer_usage_id_seq OWNER TO postgres;

--
-- Name: user_offer_usage_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.user_offer_usage_id_seq OWNED BY public.user_offer_usage.id;


--
-- Name: user_preferences; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.user_preferences (
    id integer NOT NULL,
    "userId" integer NOT NULL,
    "preferredAddress" text,
    "emailNotifications" boolean NOT NULL,
    "smsNotifications" boolean NOT NULL,
    "marketingEmails" boolean NOT NULL,
    "createdAt" timestamp with time zone DEFAULT now() NOT NULL,
    "updatedAt" timestamp with time zone DEFAULT now()
);


ALTER TABLE public.user_preferences OWNER TO postgres;

--
-- Name: user_preferences_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.user_preferences_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.user_preferences_id_seq OWNER TO postgres;

--
-- Name: user_preferences_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.user_preferences_id_seq OWNED BY public.user_preferences.id;


--
-- Name: user_profiles; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.user_profiles (
    id integer NOT NULL,
    "userId" integer NOT NULL,
    "dateOfBirth" date,
    gender public.genderenum,
    address text,
    occupation character varying(100),
    organization character varying(100),
    "profileCompletionPercent" numeric(5,2) NOT NULL,
    "createdAt" timestamp with time zone DEFAULT now() NOT NULL,
    "updatedAt" timestamp with time zone DEFAULT now()
);


ALTER TABLE public.user_profiles OWNER TO postgres;

--
-- Name: user_profiles_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.user_profiles_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.user_profiles_id_seq OWNER TO postgres;

--
-- Name: user_profiles_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.user_profiles_id_seq OWNED BY public.user_profiles.id;


--
-- Name: users; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.users (
    id integer NOT NULL,
    "roleId" integer NOT NULL,
    "firstName" character varying(50) NOT NULL,
    "lastName" character varying(50) NOT NULL,
    "fullName" character varying(100) NOT NULL,
    email character varying(100) NOT NULL,
    phone character varying(15) NOT NULL,
    password character varying(255) NOT NULL,
    status public.userstatusenum NOT NULL,
    "isEmailVerified" boolean NOT NULL,
    "isPhoneVerified" boolean NOT NULL,
    "registrationSource" public.registrationsourceenum NOT NULL,
    "createdAt" timestamp with time zone DEFAULT now() NOT NULL,
    "updatedAt" timestamp with time zone DEFAULT now(),
    "lastLoginAt" timestamp with time zone
);


ALTER TABLE public.users OWNER TO postgres;

--
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.users_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.users_id_seq OWNER TO postgres;

--
-- Name: users_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.users_id_seq OWNED BY public.users.id;


--
-- Name: vehicle_features; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.vehicle_features (
    id integer NOT NULL,
    "vehicleId" integer NOT NULL,
    "keyFeatures" json,
    "luxuryFeatures" json,
    "safetyFeatures" json,
    rating json,
    "lastModified" timestamp with time zone DEFAULT now()
);


ALTER TABLE public.vehicle_features OWNER TO postgres;

--
-- Name: vehicle_features_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.vehicle_features_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.vehicle_features_id_seq OWNER TO postgres;

--
-- Name: vehicle_features_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.vehicle_features_id_seq OWNED BY public.vehicle_features.id;


--
-- Name: vehicle_specifications; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.vehicle_specifications (
    id integer NOT NULL,
    "vehicleId" integer NOT NULL,
    seater integer NOT NULL,
    gearbox character varying(50) NOT NULL,
    engine character varying(100) NOT NULL,
    "engineCapacity" character varying(50) NOT NULL,
    "driveType" character varying(50) NOT NULL,
    "fuelType" character varying(30) NOT NULL,
    "exteriorColor" character varying(50) NOT NULL,
    interior character varying(100) NOT NULL,
    "mainImage" text NOT NULL,
    "interiorImage" text,
    "sideImage" text,
    "model3D_url" text,
    "model3D_fileSize" integer,
    "model3D_format" character varying(10),
    "model3D_uploadedAt" timestamp with time zone,
    "lastModified" timestamp with time zone DEFAULT now(),
    CONSTRAINT check_seater_positive CHECK ((seater > 0))
);


ALTER TABLE public.vehicle_specifications OWNER TO postgres;

--
-- Name: vehicle_specifications_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.vehicle_specifications_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.vehicle_specifications_id_seq OWNER TO postgres;

--
-- Name: vehicle_specifications_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.vehicle_specifications_id_seq OWNED BY public.vehicle_specifications.id;


--
-- Name: vehicle_testimonials; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.vehicle_testimonials (
    id integer NOT NULL,
    "vehicleId" integer NOT NULL,
    "testimonialText" text NOT NULL,
    "testimonialAuthor" character varying(100) NOT NULL,
    "testimonialLocation" character varying(100) NOT NULL,
    rating numeric(3,2) NOT NULL,
    "createdAt" timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT check_testimonial_rating CHECK (((rating >= (1)::numeric) AND (rating <= (5)::numeric)))
);


ALTER TABLE public.vehicle_testimonials OWNER TO postgres;

--
-- Name: vehicle_testimonials_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.vehicle_testimonials_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.vehicle_testimonials_id_seq OWNER TO postgres;

--
-- Name: vehicle_testimonials_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.vehicle_testimonials_id_seq OWNED BY public.vehicle_testimonials.id;


--
-- Name: vehicles; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.vehicles (
    id integer NOT NULL,
    "carId" character varying(50) NOT NULL,
    "gpsDeviceId" character varying(50),
    name character varying(100) NOT NULL,
    brand character varying(50) NOT NULL,
    model character varying(50) NOT NULL,
    "modelYear" integer NOT NULL,
    category public.vehiclecategoryenum NOT NULL,
    "pricePerDay" numeric(10,2) NOT NULL,
    "pricePerHour" numeric(10,2) NOT NULL,
    currency character varying(10) NOT NULL,
    "shortDescription" text,
    "fullDescription" text,
    "whyChooseText" text,
    rating numeric(3,2) NOT NULL,
    "totalReviews" integer NOT NULL,
    availability boolean NOT NULL,
    maintenance boolean NOT NULL,
    location character varying(100) NOT NULL,
    "createdAt" timestamp with time zone DEFAULT now() NOT NULL,
    "lastModified" timestamp with time zone DEFAULT now(),
    CONSTRAINT check_vehicle_price_per_day CHECK (("pricePerDay" > (0)::numeric)),
    CONSTRAINT check_vehicle_price_per_hour CHECK (("pricePerHour" > (0)::numeric)),
    CONSTRAINT check_vehicle_rating CHECK (((rating >= (0)::numeric) AND (rating <= (5)::numeric)))
);


ALTER TABLE public.vehicles OWNER TO postgres;

--
-- Name: vehicles_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.vehicles_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER SEQUENCE public.vehicles_id_seq OWNER TO postgres;

--
-- Name: vehicles_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.vehicles_id_seq OWNED BY public.vehicles.id;


--
-- Name: additional_licenses id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.additional_licenses ALTER COLUMN id SET DEFAULT nextval('public.additional_licenses_id_seq'::regclass);


--
-- Name: admins id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.admins ALTER COLUMN id SET DEFAULT nextval('public.admins_id_seq'::regclass);


--
-- Name: booking_cancellations id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.booking_cancellations ALTER COLUMN id SET DEFAULT nextval('public.booking_cancellations_id_seq'::regclass);


--
-- Name: booking_car_changes id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.booking_car_changes ALTER COLUMN id SET DEFAULT nextval('public.booking_car_changes_id_seq'::regclass);


--
-- Name: booking_extensions id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.booking_extensions ALTER COLUMN id SET DEFAULT nextval('public.booking_extensions_id_seq'::regclass);


--
-- Name: booking_history id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.booking_history ALTER COLUMN id SET DEFAULT nextval('public.booking_history_id_seq'::regclass);


--
-- Name: booking_reschedules id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.booking_reschedules ALTER COLUMN id SET DEFAULT nextval('public.booking_reschedules_id_seq'::regclass);


--
-- Name: bookings id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bookings ALTER COLUMN id SET DEFAULT nextval('public.bookings_id_seq'::regclass);


--
-- Name: loyalty_accounts id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.loyalty_accounts ALTER COLUMN id SET DEFAULT nextval('public.loyalty_accounts_id_seq'::regclass);


--
-- Name: offers id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.offers ALTER COLUMN id SET DEFAULT nextval('public.offers_id_seq'::regclass);


--
-- Name: payments id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.payments ALTER COLUMN id SET DEFAULT nextval('public.payments_id_seq'::regclass);


--
-- Name: permissions id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.permissions ALTER COLUMN id SET DEFAULT nextval('public.permissions_id_seq'::regclass);


--
-- Name: points_transactions id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.points_transactions ALTER COLUMN id SET DEFAULT nextval('public.points_transactions_id_seq'::regclass);


--
-- Name: referrals id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.referrals ALTER COLUMN id SET DEFAULT nextval('public.referrals_id_seq'::regclass);


--
-- Name: refresh_tokens id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.refresh_tokens ALTER COLUMN id SET DEFAULT nextval('public.refresh_tokens_id_seq'::regclass);


--
-- Name: role_permissions id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.role_permissions ALTER COLUMN id SET DEFAULT nextval('public.role_permissions_id_seq'::regclass);


--
-- Name: roles id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.roles ALTER COLUMN id SET DEFAULT nextval('public.roles_id_seq'::regclass);


--
-- Name: token_revocation id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.token_revocation ALTER COLUMN id SET DEFAULT nextval('public.token_revocation_id_seq'::regclass);


--
-- Name: user_documents id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_documents ALTER COLUMN id SET DEFAULT nextval('public.user_documents_id_seq'::regclass);


--
-- Name: user_offer_usage id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_offer_usage ALTER COLUMN id SET DEFAULT nextval('public.user_offer_usage_id_seq'::regclass);


--
-- Name: user_preferences id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_preferences ALTER COLUMN id SET DEFAULT nextval('public.user_preferences_id_seq'::regclass);


--
-- Name: user_profiles id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_profiles ALTER COLUMN id SET DEFAULT nextval('public.user_profiles_id_seq'::regclass);


--
-- Name: users id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users ALTER COLUMN id SET DEFAULT nextval('public.users_id_seq'::regclass);


--
-- Name: vehicle_features id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.vehicle_features ALTER COLUMN id SET DEFAULT nextval('public.vehicle_features_id_seq'::regclass);


--
-- Name: vehicle_specifications id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.vehicle_specifications ALTER COLUMN id SET DEFAULT nextval('public.vehicle_specifications_id_seq'::regclass);


--
-- Name: vehicle_testimonials id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.vehicle_testimonials ALTER COLUMN id SET DEFAULT nextval('public.vehicle_testimonials_id_seq'::regclass);


--
-- Name: vehicles id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.vehicles ALTER COLUMN id SET DEFAULT nextval('public.vehicles_id_seq'::regclass);


--
-- Data for Name: additional_licenses; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.additional_licenses (id, "userId", "licenseNumber", "licenseExpiry", "holderName", "relationType", "phoneNumber", "isVerified", "addedDate") FROM stdin;
2	1	TN02-20220001234	2026-06-30	Jane	family	9123456789	f	2025-10-30 09:47:23.423196+05:30
1	1	TN02-20220005678	2026-06-30	Jane Doe	family	9876543210	t	2025-10-30 09:40:57.414175+05:30
\.


--
-- Data for Name: admins; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.admins (id, "roleId", "adminName", email, phone, password, status, "lastLoginAt", "createdAt", "updatedAt") FROM stdin;
1	1	CRS Admin	admin@gmail.com	9999999999	$argon2id$v=19$m=65536,t=3,p=4$UQanQRLqCysoW48q2HDXNA$Uft1kS7/lIDTZzKRTPGKPnAtJjhemo5ybD+tKwM57og	active	2025-10-30 16:54:41.697804+05:30	2025-10-29 11:30:24.395389+05:30	2025-10-30 22:24:41.324719+05:30
\.


--
-- Data for Name: booking_cancellations; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.booking_cancellations (id, "bookingId", "cancellationReason", "cancellationComments", "cancellationFee", "refundAmount", "cancelledAt") FROM stdin;
\.


--
-- Data for Name: booking_car_changes; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.booking_car_changes (id, "bookingId", "previousCarId", "newCarId", "priceDifference", reason, "changedAt") FROM stdin;
\.


--
-- Data for Name: booking_extensions; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.booking_extensions (id, "bookingId", "previousEndDate", "newEndDate", "additionalDays", "additionalCost", "extendedAt") FROM stdin;
\.


--
-- Data for Name: booking_history; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.booking_history (id, "bookingId", action, details, "performedBy", "timestamp") FROM stdin;
1	BK202510291512016C9BCD	create	Booking created for Toyota Fortuner 2024 from 2025-11-01 to 2025-11-05	1	2025-10-29 15:12:00.924201+05:30
2	BK202510291512016C9BCD	update	Booking updated	1	2025-10-29 15:32:44.692887+05:30
3	BK202510291512016C9BCD	update	Booking updated	1	2025-10-29 15:33:00.5798+05:30
4	BK202510291512016C9BCD	update	Booking updated	1	2025-10-30 10:48:09.342813+05:30
\.


--
-- Data for Name: booking_reschedules; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.booking_reschedules (id, "bookingId", "previousStartDate", "previousEndDate", "newStartDate", "newEndDate", "priceDifference", "rescheduledAt") FROM stdin;
\.


--
-- Data for Name: bookings; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.bookings (id, "bookingId", "userId", "vehicleId", "startDate", "endDate", "startTime", "endTime", "bookedDates", "pickupLocation", "returnLocation", "isHourlyRate", hours, days, "baseAmount", "additionalServicesAmount", "taxAmount", "totalAmount", "securityDeposit", currency, status, "paymentStatus", "specialInstructions", "assignedLicense", "bookingDate", "lastModified") FROM stdin;
1	BK202510291512016C9BCD	1	1	2025-11-01	2025-11-05	10:00:00	18:00:00	["2025-11-01", "2025-11-02", "2025-11-03", "2025-11-04", "2025-11-05"]	Chennai Airport	Chennai T Nagar	f	0	4	20000.00	1000.00	3780.00	24780.00	5000.00	INR	confirmed	paid	Please ensure the vehicle is fully fueled	TN01AB1234	2025-10-29 15:12:00.924201+05:30	2025-10-30 10:48:09.342813+05:30
\.


--
-- Data for Name: loyalty_accounts; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.loyalty_accounts (id, "userId", "currentPoints", "totalEarned", "totalRedeemed", "membershipLevel", "memberSince", "referralCode", "totalReferrals", "lastUpdated") FROM stdin;
\.


--
-- Data for Name: offers; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.offers (id, code, icon, title, description, "badgeText", "badgeColor", "discountType", "discountValue", "minBookingAmount", "maxDiscount", "validFrom", "validTo", "usageLimit", "usedCount", "isActive", "createdAt") FROM stdin;
1	FLAT500	💰	Flat ₹500 Off	Get flat ₹500 discount on bookings above ₹5000	SAVE ₹500	#FF6B6B	flat	500.00	5000.00	\N	2025-11-01 05:30:00+05:30	2025-12-01 05:29:59+05:30	100	0	t	2025-10-30 10:26:57.102903+05:30
2	SAVE20	🎉	20% Off	Get 20% discount up to ₹1000	20% OFF	#4CAF50	percentage	20.00	3000.00	1000.00	2025-11-01 05:30:00+05:30	2026-01-01 05:29:59+05:30	500	0	t	2025-10-30 10:27:54.065397+05:30
\.


--
-- Data for Name: payments; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.payments (id, "paymentId", "bookingId", "userId", amount, currency, "paymentMethod", "paymentStatus", "transactionId", "merchantTransactionId", "paymentGateway", "paymentDate", "refundAmount", "refundDate", "refundReason", "createdAt", "updatedAt") FROM stdin;
1	PAY202510291549133AE1B2	BK202510291512016C9BCD	1	24780.00	INR	upi	paid	TID123890	TXN1234567890	Razorpay	2025-10-29 11:09:22.517135+05:30	0.00	\N	\N	2025-10-29 15:49:13.39995+05:30	2025-10-29 16:39:22.516179+05:30
\.


--
-- Data for Name: permissions; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.permissions (id, "permissionName", module, description, "createdAt") FROM stdin;
1	users:read	Users	View own profile	2025-10-29 11:51:52.135223+05:30
2	users:update	Users	Update own profile	2025-10-29 11:51:52.173385+05:30
3	vehicles:read	Vehicles	View available vehicles	2025-10-29 11:51:52.182807+05:30
4	vehicles:search	Vehicles	Search and filter vehicles	2025-10-29 11:51:52.190392+05:30
5	bookings:create	Bookings	Create new bookings	2025-10-29 11:51:52.198904+05:30
6	bookings:read	Bookings	View own bookings	2025-10-29 11:51:52.206635+05:30
7	bookings:cancel	Bookings	Cancel own bookings	2025-10-29 11:51:52.214564+05:30
8	bookings:extend	Bookings	Extend booking duration	2025-10-29 11:51:52.221636+05:30
9	payments:create	Payments	Make payments	2025-10-29 11:51:52.228853+05:30
10	payments:read	Payments	View payment history	2025-10-29 11:51:52.235482+05:30
11	loyalty:read	Loyalty	View loyalty points	2025-10-29 11:51:52.243042+05:30
12	loyalty:redeem	Loyalty	Redeem loyalty points	2025-10-29 11:51:52.249276+05:30
13	offers:read	Offers	View available offers	2025-10-29 11:51:52.256246+05:30
14	offers:apply	Offers	Apply offers to bookings	2025-10-29 11:51:52.263332+05:30
15	reviews:create	Reviews	Write vehicle reviews	2025-10-29 11:51:52.267774+05:30
16	reviews:read	Reviews	View reviews	2025-10-29 11:51:52.275753+05:30
17	users:delete	Users	Delete users	2025-10-29 12:21:10.580766+05:30
18	users:create	Users	Create new users	2025-10-29 12:21:10.625737+05:30
19	vehicles:create	Vehicles	Add new vehicles	2025-10-29 12:21:10.633927+05:30
20	vehicles:update	Vehicles	Update vehicle details	2025-10-29 12:21:10.644877+05:30
21	vehicles:delete	Vehicles	Delete vehicles	2025-10-29 12:21:10.651629+05:30
22	bookings:manage	Bookings	Manage all bookings	2025-10-29 12:21:10.658259+05:30
23	payments:refund	Payments	Process refunds	2025-10-29 12:21:10.67572+05:30
24	loyalty:manage	Loyalty	Manage loyalty program	2025-10-29 12:21:10.686176+05:30
25	offers:create	Offers	Create new offers	2025-10-29 12:21:10.695312+05:30
26	offers:manage	Offers	Manage all offers	2025-10-29 12:21:10.70739+05:30
27	reviews:delete	Reviews	Delete reviews	2025-10-29 12:21:10.712446+05:30
28	rbac:manage	RBAC	Manage roles and permissions	2025-10-29 12:21:10.72262+05:30
29	admin:manage	Admin	Manage admin accounts	2025-10-29 12:21:10.728417+05:30
\.


--
-- Data for Name: points_transactions; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.points_transactions (id, "userId", type, points, reason, "relatedId", "transactionDate") FROM stdin;
\.


--
-- Data for Name: referrals; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.referrals (id, "referrerId", "refereeEmail", "referralCode", "signupDate", "firstBookingDate", "pointsEarned", status) FROM stdin;
\.


--
-- Data for Name: refresh_tokens; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.refresh_tokens (id, "accountId", "accountType", token, jti, "expiresAt", "createdAt", revoked, "revokedAt", "replacedBy", "ipAddress", "userAgent") FROM stdin;
1	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOjEsInR5cGUiOiJyZWZyZXNoIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiJmMTIzZGNiZC02MTU5LTRiYTMtYWYyZS0xMmQ0ZGE1ZTAyYmUiLCJleHAiOjE3NjIzMDQwNDEuODAzMTg0fQ.6lxlME2exEweQOxtDOzIYPBrT0q8Cz_9MUTUNSOZPpI	f123dcbd-6159-4ba3-af2e-12d4da5e02be	2025-11-05 06:24:01.803184+05:30	2025-10-29 11:54:01.770693+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
2	1	user	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOjEsInR5cGUiOiJyZWZyZXNoIiwiYWNjb3VudF90eXBlIjoidXNlciIsImp0aSI6ImRlNjM4M2JhLWNjYWYtNDEzYS04MDdmLTI0M2NhZmU2YzEyYiIsImV4cCI6MTc2MjMwNDU4MS40NjQ2NjN9.K4m5W5eIok8PUlYq62UEq0sQtWoRmi8rUbgFo1zeme0	de6383ba-ccaf-413a-807f-243cafe6c12b	2025-11-05 06:33:01.464663+05:30	2025-10-29 12:03:01.417047+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
3	1	user	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOjEsInR5cGUiOiJyZWZyZXNoIiwiYWNjb3VudF90eXBlIjoidXNlciIsImp0aSI6ImIyMTRmMzk0LWEyYTYtNDk1ZC04M2ZlLTkyNTU1YmY0ZDZlMCIsImV4cCI6MTc2MjMwNDU5Ny42OTczMjd9.umSfV9ZhkOqWAJKH-MUAFoCeFqhvi-kXq8scRp0VkzQ	b214f394-a2a6-495d-83fe-92555bf4d6e0	2025-11-05 06:33:17.697327+05:30	2025-10-29 12:03:17.695993+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
4	1	user	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOjEsInR5cGUiOiJyZWZyZXNoIiwiYWNjb3VudF90eXBlIjoidXNlciIsImp0aSI6IjdmOTkzZDY1LTQ4MDgtNDY5Mi04OTdkLWZmZDE4Y2I5MzY2NSIsImV4cCI6MTc2MjMwNDc5OC4zMDcxMTl9.kF6F6rdsX1YEUe0OUx4sjo-s0XoCgu54VNQLqceoHa0	7f993d65-4808-4692-897d-ffd18cb93665	2025-11-05 06:36:38.307119+05:30	2025-10-29 12:06:38.304295+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
5	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOjEsInR5cGUiOiJyZWZyZXNoIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiI0M2ZjZGQwYy05YTk5LTRiNzgtODQzYy0wMzk2MWZjMDYwYzQiLCJleHAiOjE3NjIzMDUxNjYuOTYzMDQzfQ.kNd0XVCokWQ6fk39LlsHeBWS2oufdbeaNqXwEo21L0Q	43fcdd0c-9a99-4b78-843c-03961fc060c4	2025-11-05 06:42:46.963043+05:30	2025-10-29 12:12:46.954234+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
6	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOjEsInR5cGUiOiJyZWZyZXNoIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiIxYjhhNjFiMS00MTlhLTQzMjktOWI3My00MzU2MGY2NWQ4ZGEiLCJleHAiOjE3NjIzMDUyOTQuODgyMjExfQ.ZkhD7ysN8o-MUX2C1XeWlKHPx904FikcbOwqGjWffY0	1b8a61b1-419a-4329-9b73-43560f65d8da	2025-11-05 06:44:54.882211+05:30	2025-10-29 12:14:54.879761+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
7	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOjEsInR5cGUiOiJyZWZyZXNoIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiIzOTI3ZDM3Yi05NGZlLTQ2OTMtOTQyOC04MGFjMGMwYTVjNGQiLCJleHAiOjE3NjIzMDUzMzEuNTY5NzMyfQ.VyzhiNEN8XUoypH8dhr1TNyivq20AR2pLRNWioepuJI	3927d37b-94fe-4693-9428-80ac0c0a5c4d	2025-11-05 06:45:31.569732+05:30	2025-10-29 12:15:31.566927+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
8	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOjEsInR5cGUiOiJyZWZyZXNoIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiIxMWIxYWMyMC05NWE1LTRhOGMtYTk1My03MTRjMjQzMjczMzkiLCJleHAiOjE3NjIzMDU4MDMuNzI3OTA5fQ.uEgMkXBOhLNYYEFmFu43EfSqvrJ9LgUV4L2oMapWz5k	11b1ac20-95a5-4a8c-a953-714c24327339	2025-11-05 06:53:23.727909+05:30	2025-10-29 12:23:23.687542+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
9	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOjEsInR5cGUiOiJyZWZyZXNoIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiJmMDU4YWFhOS02MjU4LTQ2MWQtOTIxOS04ODE4MTFjM2U3YTYiLCJleHAiOjE3NjIzMDU4NjAuMzM5NDk4fQ.1wcz6iqTrqdJqRZHHzivKU-QgcH_OpolNco4c9TUxUY	f058aaa9-6258-461d-9219-881811c3e7a6	2025-11-05 06:54:20.339498+05:30	2025-10-29 12:24:20.337235+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
10	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOjEsInR5cGUiOiJyZWZyZXNoIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiJlMjBiMWJhMi0xNjBhLTQ0MmItYTdlZi0zOTUyNTc5ZGRlZjUiLCJleHAiOjE3NjIzMDYzNjEuNDQ0ODQ4fQ.gC_zWg9yE3AUQ8_jcBbTqn-gNkd3x2orMVk64AuG85s	e20b1ba2-160a-442b-a7ef-3952579ddef5	2025-11-05 07:02:41.444848+05:30	2025-10-29 12:32:41.405624+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
11	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOjEsInR5cGUiOiJyZWZyZXNoIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiI0NGYzMWZkOC0zZjVmLTRlOTQtOGE4NS0wZjI1NmU0MmRlNzQiLCJleHAiOjE3NjIzMjY1MDh9.b5hH2Vaxh4F6M8fY_2tBhWGU3l6vI3E81cK6m7_Q5Is	44f31fd8-3f5f-4e94-8a85-0f256e42de74	2025-11-05 07:08:28.392566+05:30	2025-10-29 12:38:28.353723+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
12	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOjEsImFjY291bnRfdHlwZSI6ImFkbWluIiwianRpIjoiMDFjZGMxMGUtYjQyZS00NTA3LWI1YmItNGUxYjFlMTg3ZTk4IiwiZXhwIjoxNzYyMzI2ODk3fQ.h3rAZLak2d9sq1TemiEOwKkPIS3uAQSBRO3HrhVlG54	01cdc10e-b42e-4507-b5bb-4e1b1e187e98	2025-11-05 07:14:57.366255+05:30	2025-10-29 12:44:57.326545+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
13	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOjEsImFjY291bnRfdHlwZSI6ImFkbWluIiwianRpIjoiMGRlMTFiNTctM2QyNi00NzhkLTk1OWUtYzY1OTBlZDEwNDdiIiwiZXhwIjoxNzYyMzA3MzY0fQ.RPuAE-xIZ-sPWpImoPwLIOzi2nZVwO6bs6YuHmInmVQ	0de11b57-3d26-478d-959e-c6590ed1047b	2025-11-05 07:19:24.544009+05:30	2025-10-29 12:49:24.502732+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
14	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiIwYWFhMGIyOS1lMzA3LTRmM2MtYjcxNS0yMjI3ZTM5ZjRmZmUiLCJleHAiOjE3NjIzMDc1MDh9.4TVmKDv6AvH2vqtmL0CoxmgYRhXEl9J8dmTUdixZowc	0aaa0b29-e307-4f3c-b715-2227e39f4ffe	2025-11-05 07:21:48.142982+05:30	2025-10-29 12:51:48.108969+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
15	1	user	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoidXNlciIsImp0aSI6IjdkOTkwNmI3LWEwODQtNGE3Yi04ZGU4LWQzODYwNmE3MGZhNyIsImV4cCI6MTc2MjMwNzU0MX0.K9MrFrez1CDEDO0M9lXWNOhK8JEmlqs4fF-x9YC5LXY	7d9906b7-a084-4a7b-8de8-d38606a70fa7	2025-11-05 07:22:21.405102+05:30	2025-10-29 12:52:21.402138+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
16	1	user	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoidXNlciIsImp0aSI6IjAyMzNhMjVkLThlZTUtNGU0My04MjU4LWRlYTEyNDY1NTQwMyIsImV4cCI6MTc2MjMwNzcwOX0.8va2QWxpSwVAg50yyoqWe07clqUOxU-1E2h-7HhCrqs	0233a25d-8ee5-4e43-8258-dea124655403	2025-11-05 07:25:09.322542+05:30	2025-10-29 12:55:09.31991+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
17	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiI5NzcyNTA4My0wYzAwLTQ3NTgtODc2MC1jZDg0NmIzNGRiZTYiLCJleHAiOjE3NjIzMDc3Mjl9.QnokxuahNcbBeEmJXAeEZY_Vrrr4vevH7apzYEqtS0k	97725083-0c00-4758-8760-cd846b34dbe6	2025-11-05 07:25:29.461997+05:30	2025-10-29 12:55:29.459631+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
18	1	user	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoidXNlciIsImp0aSI6IjIxOTRjYTE2LWMyMzYtNGRhMS05ZWY0LTRlMDZlNWFiZTNlMSIsImV4cCI6MTc2MjMxMzI4MH0.ZODVzwSjfmwWWzNegcDO0xNYnheW2FkxLgxZ5uB5aFc	2194ca16-c236-4da1-9ef4-4e06e5abe3e1	2025-11-05 08:58:00.849608+05:30	2025-10-29 14:28:00.816559+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
19	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiIwZmYyZGU5OC1lYWZmLTRlZTEtOWE3ZC0xYzNhMTBmYTNmYzYiLCJleHAiOjE3NjIzMTMzMDZ9.ufgtWlA8eXTLKlNOoPQElvgfzXzVW2zzEw69Tw7Ogv0	0ff2de98-eaff-4ee1-9a7d-1c3a10fa3fc6	2025-11-05 08:58:26.610395+05:30	2025-10-29 14:28:26.609523+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
20	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiI4NGI0MjBmNC00NGFmLTQ5MGMtODY0OC01MzdjYjYwMDAxOWYiLCJleHAiOjE3NjIzMTQ4Nzh9.QbWNYdEs5GtyG3vv4mMLL66R8WsprYyw-C6kP1EjDow	84b420f4-44af-490c-8648-537cb600019f	2025-11-05 09:24:38.165086+05:30	2025-10-29 14:54:38.120569+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
21	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiIwOTJiZDI4OC1hOTViLTQ1NTEtOGE3OS04MDYzY2QyOTNhNzkiLCJleHAiOjE3NjIzMTU4NDF9.lrXfJ9XWbYX7xxrQ9ihEH71q32lSy82GiQLo1rzSFdw	092bd288-a95b-4551-8a79-8063cd293a79	2025-11-05 09:40:41.724931+05:30	2025-10-29 15:10:41.68539+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
22	1	user	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoidXNlciIsImp0aSI6ImRhY2VhNWE2LWEyMjQtNGI0NC04ODRmLTRhMzJmOTY1NTA4NyIsImV4cCI6MTc2MjMxNTg4NX0.eJb7ZrZ1mczYRCYt-MZsdcOVMQRe00n0Us_Q8WFeM_o	dacea5a6-a224-4b44-884f-4a32f9655087	2025-11-05 09:41:25.467223+05:30	2025-10-29 15:11:25.46331+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
23	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiJhNTg1ZThiMS0zYjY1LTRmYTItYjk1Zi1iM2ExMWVkOGJmZjMiLCJleHAiOjE3NjIzMTgxMzF9.WtZKDthUoaZMWM-s5ocRGQZxCW-8uYUVk217rRte2gU	a585e8b1-3b65-4fa2-b95f-b3a11ed8bff3	2025-11-05 10:18:51.255393+05:30	2025-10-29 15:48:51.200425+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
24	1	user	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoidXNlciIsImp0aSI6IjFjMDAwOTViLTU0YTgtNDhlNy1iODZkLWM1NTNlYTM3ZmUxMiIsImV4cCI6MTc2MjMxODMzM30.fcFS0NmBbIeVUF3X14PTqdepptPtsYeSRF82ZqmKtOU	1c00095b-54a8-48e7-b86d-c553ea37fe12	2025-11-05 10:22:13.378484+05:30	2025-10-29 15:52:13.372129+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
25	1	user	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoidXNlciIsImp0aSI6IjFkNTRlYmVjLWJkNTYtNDYwYy1hMjAzLTIxNzY4ZmI2ZGNmZSIsImV4cCI6MTc2MjMyMzU3Mn0.ETk1fm3qHgMnqZGBh0wN82fOxSxEMTbY35JiJtlbfC4	1d54ebec-bd56-460c-a203-21768fb6dcfe	2025-11-05 11:49:32.604338+05:30	2025-10-29 17:19:32.575207+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
26	1	user	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoidXNlciIsImp0aSI6ImUzZTA0ODViLTYzMDctNGU0MS1hMGQ1LTFjNzFkMTYwNDhiMSIsImV4cCI6MTc2MjMyMzk0NX0.OxXK53kzgBwwF4jK5awNjYn29j5tP-piCgZC9EgGWXY	e3e0485b-6307-4e41-a0d5-1c71d16048b1	2025-11-05 11:55:45.92177+05:30	2025-10-29 17:25:45.91423+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
27	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiIzMGZjNTY0My1hOGQ0LTRiNWUtYTQ4Ni1jOTNjNzc1ODg3MDgiLCJleHAiOjE3NjIzMjM5Nzd9.4OyrQcbBxGr3q-Nv5Uk951Q_eNvSMrj85f94PiNHvnY	30fc5643-a8d4-4b5e-a486-c93c77588708	2025-11-05 11:56:17.021059+05:30	2025-10-29 17:26:17.020082+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
28	1	user	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoidXNlciIsImp0aSI6IjVlZmNkNTllLThmNzktNGZkMC1hZDVhLTI2MDM0OGYzM2EwNCIsImV4cCI6MTc2MjM4MTU3NX0.hvekaWf32LjnbP3N_0cHRXCLpzhNlnaQIref_hz3tsA	5efcd59e-8f79-4fd0-ad5a-260348f33a04	2025-11-06 03:56:15.755677+05:30	2025-10-30 09:26:15.713771+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
29	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiI4MDZkYWY3ZS00NjkwLTQyN2UtOTZlZC1hMzM5YWJmOGMwODIiLCJleHAiOjE3NjIzODE3NTh9.6Yxw5xCwibDwghGKGcOEmVlIVjHMMBYs4L4gnpotPtc	806daf7e-4690-427e-96ed-a339abf8c082	2025-11-06 03:59:18.455488+05:30	2025-10-30 09:29:18.452922+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
30	1	user	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoidXNlciIsImp0aSI6IjA1ZGFiY2Y2LTczMDAtNDI4MS05MTFkLTI1MzE5YWI1OTVlNSIsImV4cCI6MTc2MjM4MjM2MH0.Ft68K1M3AQs8eYie4OoGNuaVFppo_93JsXtastgfroI	05dabcf6-7300-4281-911d-25319ab595e5	2025-11-06 04:09:20.783249+05:30	2025-10-30 09:39:20.745976+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
31	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiJkNDIyZGY0Ni00ZjYyLTRmZmQtODQ1Yi0yYTFmYzU3NGZmN2IiLCJleHAiOjE3NjIzODMyNDF9.WQEg8pfR_1R9EmCrf33_2eF2geuGnCMIlpfoUapHjxs	d422df46-4f62-4ffd-845b-2a1fc574ff7b	2025-11-06 04:24:01.386627+05:30	2025-10-30 09:54:01.378136+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
32	1	user	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoidXNlciIsImp0aSI6IjVlZTBlNDg4LTg4ODUtNDg4Zi04MThhLTFiOGEyNGQ2YmQyNyIsImV4cCI6MTc2MjM4NTE4Mn0.BG6awad0my09poGoVBSw9x3qwwm6u5dQ1B2K3oFO5gg	5ee0e488-8885-488f-818a-1b8a24d6bd27	2025-11-06 04:56:22.286386+05:30	2025-10-30 10:26:22.24328+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
33	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiJmODM5ZjZlNC1jMzMwLTRiZDYtYTdmOS0yNDNmNjBhZmI1YzQiLCJleHAiOjE3NjIzODUyMTN9.stK1DeHxV8ICtUpd2mAH-Kr3XhMLgACUXwWXC8Pl7uc	f839f6e4-c330-4bd6-a7f9-243f60afb5c4	2025-11-06 04:56:53.959201+05:30	2025-10-30 10:26:53.957242+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
34	1	user	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoidXNlciIsImp0aSI6IjRjOTEwNzI3LTlmODYtNDdmOC1iOWZkLWQ2NTdkYWY3YmIyYiIsImV4cCI6MTc2MjM4NTM2MH0.bwZPAkHngG0Vjt-z-AKu-LM7WwJgGHd-AWclW5mb6Vs	4c910727-9f86-47f8-b9fd-d657daf7bb2b	2025-11-06 04:59:20.866246+05:30	2025-10-30 10:29:20.864217+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
35	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiI5NjM0NzM2NS0zNWM4LTRhM2EtODlmYy0wYmNjZjdjNDUzMDMiLCJleHAiOjE3NjI0MDk0MzV9.UKS2OsrM-N5_66U-YYUKQydCnJmjBUDmwk1k-d9EPs4	96347365-35c8-4a3a-89fc-0bccf7c45303	2025-11-06 11:40:35.804778+05:30	2025-10-30 17:10:35.766928+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
36	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiI5ZmE0YjQ1Mi0wZTA0LTQwNDQtOTU3NS1lYzQwMjgxY2VkYzYiLCJleHAiOjE3NjI0MjM1OTB9.irOk9hQhUWeuxYghzH0QpMEWMgqRx-xWKcV_o5vLUKE	9fa4b452-0e04-4044-9575-ec40281cedc6	2025-11-06 15:36:30.46294+05:30	2025-10-30 21:06:30.432233+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
37	1	user	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoidXNlciIsImp0aSI6IjBmZjEwZmY2LTUwODgtNGU0My04MDMwLTc0NzdlMDYwMGMyMiIsImV4cCI6MTc2MjQyMzc1NH0.d3FACGJUYoGv1s7PVH9VAOvN9FuOi01jCFu6-CDYBW4	0ff10ff6-5088-4e43-8030-7477e0600c22	2025-11-06 15:39:14.114801+05:30	2025-10-30 21:09:14.114015+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
38	1	user	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoidXNlciIsImp0aSI6ImE0ZjhkNTYyLWI1YzUtNDYwYS1hMTJlLTI3OTdkMWQwMjM1MSIsImV4cCI6MTc2MjQyNDM1OX0.NyL2Wu9Lje3X2gxsjcX7caIY2v4opxf5zy05bHN4BRw	a4f8d562-b5c5-460a-a12e-2797d1d02351	2025-11-06 15:49:19.965003+05:30	2025-10-30 21:19:19.959394+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
39	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiJmZGE3NDRiMi03MmYwLTQxZDYtYjM4NS0yMDQ1MTE3YzE3YWEiLCJleHAiOjE3NjI0MjQ0MTN9.ZsXgccPQM9eTSejEY9MP4SmlYOCZiK3aHshaqTtYXS4	fda744b2-72f0-41d6-b385-2045117c17aa	2025-11-06 15:50:13.123353+05:30	2025-10-30 21:20:13.121891+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
40	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiJlODE4NWMyNS1mYzk2LTQxNmEtODI3Ni0zZTc1YjQxMTRlZWMiLCJleHAiOjE3NjI0Mjc2MDJ9.n18-uheGfXuQP8ybJJ4fCwgNUfjZB1eSLXxjRhQQ1kw	e8185c25-fc96-416a-8276-3e75b4114eec	2025-11-06 16:43:22.468189+05:30	2025-10-30 22:13:22.416213+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
41	1	admin	eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwiYWNjb3VudF90eXBlIjoiYWRtaW4iLCJqdGkiOiJiZTEwOThiNi1kY2MzLTQ2NmItOWU5Mi0wN2Q5MTE4MzIyNjEiLCJleHAiOjE3NjI0MjgyODF9.drUhUea0rYZnL6FfsVdoydM4BrtvmpuvIBibQED3BL0	be1098b6-dcc3-466b-9e92-07d911832261	2025-11-06 16:54:41.809882+05:30	2025-10-30 22:24:41.743896+05:30	f	\N	\N	127.0.0.1	Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36
\.


--
-- Data for Name: role_permissions; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.role_permissions (id, "roleId", "permissionId", "createdByAdminId", "createdAt") FROM stdin;
1	2	1	1	2025-10-29 11:51:52.281408+05:30
2	2	2	1	2025-10-29 11:51:52.317352+05:30
3	2	3	1	2025-10-29 11:51:52.326132+05:30
4	2	4	1	2025-10-29 11:51:52.337184+05:30
5	2	5	1	2025-10-29 11:51:52.348686+05:30
6	2	6	1	2025-10-29 11:51:52.358873+05:30
7	2	7	1	2025-10-29 11:51:52.371057+05:30
8	2	8	1	2025-10-29 11:51:52.382529+05:30
9	2	9	1	2025-10-29 11:51:52.392681+05:30
10	2	10	1	2025-10-29 11:51:52.400705+05:30
11	2	11	1	2025-10-29 11:51:52.409622+05:30
12	2	12	1	2025-10-29 11:51:52.418066+05:30
13	2	13	1	2025-10-29 11:51:52.429998+05:30
14	2	14	1	2025-10-29 11:51:52.437221+05:30
15	2	15	1	2025-10-29 11:51:52.445642+05:30
16	2	16	1	2025-10-29 11:51:52.454133+05:30
17	1	1	1	2025-10-29 12:21:10.736294+05:30
18	1	2	1	2025-10-29 12:21:10.774029+05:30
19	1	17	1	2025-10-29 12:21:10.781158+05:30
20	1	18	1	2025-10-29 12:21:10.78867+05:30
21	1	3	1	2025-10-29 12:21:10.795139+05:30
22	1	4	1	2025-10-29 12:21:10.801343+05:30
23	1	19	1	2025-10-29 12:21:10.808169+05:30
24	1	20	1	2025-10-29 12:21:10.814152+05:30
25	1	21	1	2025-10-29 12:21:10.821332+05:30
26	1	5	1	2025-10-29 12:21:10.827595+05:30
27	1	6	1	2025-10-29 12:21:10.834529+05:30
28	1	7	1	2025-10-29 12:21:10.841259+05:30
29	1	8	1	2025-10-29 12:21:10.847474+05:30
30	1	22	1	2025-10-29 12:21:10.855106+05:30
31	1	9	1	2025-10-29 12:21:10.863694+05:30
32	1	10	1	2025-10-29 12:21:10.870906+05:30
33	1	23	1	2025-10-29 12:21:10.875803+05:30
34	1	11	1	2025-10-29 12:21:10.881681+05:30
35	1	12	1	2025-10-29 12:21:10.888567+05:30
36	1	24	1	2025-10-29 12:21:10.894647+05:30
37	1	13	1	2025-10-29 12:21:10.902589+05:30
38	1	14	1	2025-10-29 12:21:10.908052+05:30
39	1	25	1	2025-10-29 12:21:10.913742+05:30
40	1	26	1	2025-10-29 12:21:10.921286+05:30
41	1	15	1	2025-10-29 12:21:10.927196+05:30
42	1	16	1	2025-10-29 12:21:10.934102+05:30
43	1	27	1	2025-10-29 12:21:10.939931+05:30
44	1	28	1	2025-10-29 12:21:10.945228+05:30
45	1	29	1	2025-10-29 12:21:10.952344+05:30
\.


--
-- Data for Name: roles; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.roles (id, "roleName", description, "createdByAdminId", "isSystemRole", "createdAt", "updatedAt") FROM stdin;
1	admin	Administrator with full system access	\N	t	2025-10-29 11:30:24.325493+05:30	2025-10-29 11:30:24.325493+05:30
2	user	Regular customer with full access	1	t	2025-10-29 11:51:52.0826+05:30	2025-10-29 11:51:52.0826+05:30
\.


--
-- Data for Name: token_revocation; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.token_revocation (id, jti, "accountId", "accountType", reason, "revokedAt", "expiresAt") FROM stdin;
\.


--
-- Data for Name: user_documents; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.user_documents (id, "userId", "aadharNumber", "panNumber", "licenseNumber", "licenseExpiry", "licenseVerified", "aadharVerified", "panVerified", "lastModified") FROM stdin;
1	1	1234-5678-9012	ABCDE1234F	TN01-20230001234	2027-12-31	f	t	f	2025-10-30 09:55:34.924118+05:30
\.


--
-- Data for Name: user_offer_usage; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.user_offer_usage (id, "userId", "offerId", "bookingId", "discountApplied", "usedAt") FROM stdin;
\.


--
-- Data for Name: user_preferences; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.user_preferences (id, "userId", "preferredAddress", "emailNotifications", "smsNotifications", "marketingEmails", "createdAt", "updatedAt") FROM stdin;
1	1	mtp	t	t	f	2025-10-30 09:28:45.587261+05:30	2025-10-30 09:28:45.587261+05:30
\.


--
-- Data for Name: user_profiles; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.user_profiles (id, "userId", "dateOfBirth", gender, address, occupation, organization, "profileCompletionPercent", "createdAt", "updatedAt") FROM stdin;
1	1	2025-10-29	male	string	string	string	100.00	2025-10-29 17:30:49.005701+05:30	2025-10-29 17:30:49.005701+05:30
\.


--
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.users (id, "roleId", "firstName", "lastName", "fullName", email, phone, password, status, "isEmailVerified", "isPhoneVerified", "registrationSource", "createdAt", "updatedAt", "lastLoginAt") FROM stdin;
1	2	mano	vignesh	mano vignesh	mano@gmail.com	9865212345	$argon2id$v=19$m=65536,t=3,p=4$vaoW8NYe5Xxz9ROaCdLY5Q$6zYvpUBaNZU8y0Z6LOCuUSM16G2TFUpI5rPOJiRAd3Q	active	f	f	web	2025-10-29 12:00:27.764989+05:30	2025-10-30 21:19:19.850169+05:30	2025-10-30 15:49:19.947207+05:30
\.


--
-- Data for Name: vehicle_features; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.vehicle_features (id, "vehicleId", "keyFeatures", "luxuryFeatures", "safetyFeatures", rating, "lastModified") FROM stdin;
1	1	["7-Seater SUV", "Automatic Transmission", "4WD System", "Diesel Engine"]	["Leather Seats", "Premium Audio System", "Climate Control", "Electric Sunroof"]	["7 Airbags", "ABS with EBD", "Hill Assist Control", "Vehicle Stability Control"]	{"comfort": 4.8, "performance": 4.7, "safety": 4.9, "value": 4.5}	2025-10-29 14:30:48.930779+05:30
\.


--
-- Data for Name: vehicle_specifications; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.vehicle_specifications (id, "vehicleId", seater, gearbox, engine, "engineCapacity", "driveType", "fuelType", "exteriorColor", interior, "mainImage", "interiorImage", "sideImage", "model3D_url", "model3D_fileSize", "model3D_format", "model3D_uploadedAt", "lastModified") FROM stdin;
1	1	7	Automatic	2.8L Turbocharged	2755 cc	4WD	Diesel	Pearl White	Black Leather Seats	https://example.com/images/fortuner-main.jpg	https://example.com/images/fortuner-interior.jpg	https://example.com/images/fortuner-side.jpg	\N	\N	glb	\N	2025-10-29 14:29:58.129632+05:30
\.


--
-- Data for Name: vehicle_testimonials; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.vehicle_testimonials (id, "vehicleId", "testimonialText", "testimonialAuthor", "testimonialLocation", rating, "createdAt") FROM stdin;
1	1	Amazing SUV for our family trip to Ooty. Very comfortable and powerful!	Rajesh Kumar	Chennai	4.80	2025-10-29 14:31:10.581205+05:30
\.


--
-- Data for Name: vehicles; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.vehicles (id, "carId", "gpsDeviceId", name, brand, model, "modelYear", category, "pricePerDay", "pricePerHour", currency, "shortDescription", "fullDescription", "whyChooseText", rating, "totalReviews", availability, maintenance, location, "createdAt", "lastModified") FROM stdin;
1	TYT-FOR-2024-001	GPS-TYT-001	Toyota Fortuner 2024	Toyota	Fortuner	2024	SUV	5000.00	500.00	INR	Premium 7-seater SUV with powerful diesel engine	The Toyota Fortuner is a premium SUV that combines style, comfort, and performance. Perfect for family trips and long drives.	Spacious interiors, best-in-class safety, and proven reliability	0.00	0	t	f	Chennai	2025-10-29 14:29:22.530488+05:30	2025-10-29 14:29:22.530488+05:30
\.


--
-- Name: additional_licenses_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.additional_licenses_id_seq', 2, true);


--
-- Name: admins_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.admins_id_seq', 1, true);


--
-- Name: booking_cancellations_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.booking_cancellations_id_seq', 1, false);


--
-- Name: booking_car_changes_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.booking_car_changes_id_seq', 1, false);


--
-- Name: booking_extensions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.booking_extensions_id_seq', 1, false);


--
-- Name: booking_history_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.booking_history_id_seq', 4, true);


--
-- Name: booking_reschedules_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.booking_reschedules_id_seq', 1, false);


--
-- Name: bookings_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.bookings_id_seq', 1, true);


--
-- Name: loyalty_accounts_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.loyalty_accounts_id_seq', 1, false);


--
-- Name: offers_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.offers_id_seq', 2, true);


--
-- Name: payments_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.payments_id_seq', 1, true);


--
-- Name: permissions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.permissions_id_seq', 29, true);


--
-- Name: points_transactions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.points_transactions_id_seq', 1, false);


--
-- Name: referrals_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.referrals_id_seq', 1, false);


--
-- Name: refresh_tokens_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.refresh_tokens_id_seq', 41, true);


--
-- Name: role_permissions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.role_permissions_id_seq', 45, true);


--
-- Name: roles_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.roles_id_seq', 2, true);


--
-- Name: token_revocation_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.token_revocation_id_seq', 1, false);


--
-- Name: user_documents_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.user_documents_id_seq', 1, true);


--
-- Name: user_offer_usage_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.user_offer_usage_id_seq', 1, false);


--
-- Name: user_preferences_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.user_preferences_id_seq', 1, true);


--
-- Name: user_profiles_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.user_profiles_id_seq', 1, true);


--
-- Name: users_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.users_id_seq', 1, true);


--
-- Name: vehicle_features_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.vehicle_features_id_seq', 1, true);


--
-- Name: vehicle_specifications_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.vehicle_specifications_id_seq', 1, true);


--
-- Name: vehicle_testimonials_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.vehicle_testimonials_id_seq', 2, true);


--
-- Name: vehicles_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.vehicles_id_seq', 1, true);


--
-- Name: additional_licenses additional_licenses_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.additional_licenses
    ADD CONSTRAINT additional_licenses_pkey PRIMARY KEY (id);


--
-- Name: admins admins_phone_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.admins
    ADD CONSTRAINT admins_phone_key UNIQUE (phone);


--
-- Name: admins admins_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.admins
    ADD CONSTRAINT admins_pkey PRIMARY KEY (id);


--
-- Name: booking_cancellations booking_cancellations_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.booking_cancellations
    ADD CONSTRAINT booking_cancellations_pkey PRIMARY KEY (id);


--
-- Name: booking_car_changes booking_car_changes_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.booking_car_changes
    ADD CONSTRAINT booking_car_changes_pkey PRIMARY KEY (id);


--
-- Name: booking_extensions booking_extensions_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.booking_extensions
    ADD CONSTRAINT booking_extensions_pkey PRIMARY KEY (id);


--
-- Name: booking_history booking_history_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.booking_history
    ADD CONSTRAINT booking_history_pkey PRIMARY KEY (id);


--
-- Name: booking_reschedules booking_reschedules_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.booking_reschedules
    ADD CONSTRAINT booking_reschedules_pkey PRIMARY KEY (id);


--
-- Name: bookings bookings_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bookings
    ADD CONSTRAINT bookings_pkey PRIMARY KEY (id);


--
-- Name: loyalty_accounts loyalty_accounts_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.loyalty_accounts
    ADD CONSTRAINT loyalty_accounts_pkey PRIMARY KEY (id);


--
-- Name: offers offers_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.offers
    ADD CONSTRAINT offers_pkey PRIMARY KEY (id);


--
-- Name: payments payments_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.payments
    ADD CONSTRAINT payments_pkey PRIMARY KEY (id);


--
-- Name: permissions permissions_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.permissions
    ADD CONSTRAINT permissions_pkey PRIMARY KEY (id);


--
-- Name: points_transactions points_transactions_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.points_transactions
    ADD CONSTRAINT points_transactions_pkey PRIMARY KEY (id);


--
-- Name: referrals referrals_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.referrals
    ADD CONSTRAINT referrals_pkey PRIMARY KEY (id);


--
-- Name: refresh_tokens refresh_tokens_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.refresh_tokens
    ADD CONSTRAINT refresh_tokens_pkey PRIMARY KEY (id);


--
-- Name: refresh_tokens refresh_tokens_token_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.refresh_tokens
    ADD CONSTRAINT refresh_tokens_token_key UNIQUE (token);


--
-- Name: role_permissions role_permissions_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.role_permissions
    ADD CONSTRAINT role_permissions_pkey PRIMARY KEY (id);


--
-- Name: roles roles_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.roles
    ADD CONSTRAINT roles_pkey PRIMARY KEY (id);


--
-- Name: token_revocation token_revocation_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.token_revocation
    ADD CONSTRAINT token_revocation_pkey PRIMARY KEY (id);


--
-- Name: user_documents user_documents_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_documents
    ADD CONSTRAINT user_documents_pkey PRIMARY KEY (id);


--
-- Name: user_offer_usage user_offer_usage_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_offer_usage
    ADD CONSTRAINT user_offer_usage_pkey PRIMARY KEY (id);


--
-- Name: user_preferences user_preferences_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_preferences
    ADD CONSTRAINT user_preferences_pkey PRIMARY KEY (id);


--
-- Name: user_profiles user_profiles_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_profiles
    ADD CONSTRAINT user_profiles_pkey PRIMARY KEY (id);


--
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- Name: vehicle_features vehicle_features_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.vehicle_features
    ADD CONSTRAINT vehicle_features_pkey PRIMARY KEY (id);


--
-- Name: vehicle_specifications vehicle_specifications_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.vehicle_specifications
    ADD CONSTRAINT vehicle_specifications_pkey PRIMARY KEY (id);


--
-- Name: vehicle_testimonials vehicle_testimonials_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.vehicle_testimonials
    ADD CONSTRAINT vehicle_testimonials_pkey PRIMARY KEY (id);


--
-- Name: vehicles vehicles_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.vehicles
    ADD CONSTRAINT vehicles_pkey PRIMARY KEY (id);


--
-- Name: idx_additional_licenses_check_duplicate; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX idx_additional_licenses_check_duplicate ON public.additional_licenses USING btree ("licenseNumber", "phoneNumber");


--
-- Name: idx_booking_history_booking_timestamp; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_booking_history_booking_timestamp ON public.booking_history USING btree ("bookingId", "timestamp");


--
-- Name: idx_bookings_status_payment; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bookings_status_payment ON public.bookings USING btree (status, "paymentStatus");


--
-- Name: idx_bookings_user_status; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bookings_user_status ON public.bookings USING btree ("userId", status);


--
-- Name: idx_bookings_vehicle_dates; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_bookings_vehicle_dates ON public.bookings USING btree ("vehicleId", "startDate", "endDate");


--
-- Name: idx_offer_usage_user_offer; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_offer_usage_user_offer ON public.user_offer_usage USING btree ("userId", "offerId");


--
-- Name: idx_offers_active_validity; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_offers_active_validity ON public.offers USING btree ("isActive", "validFrom", "validTo");


--
-- Name: idx_payments_booking_status; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_payments_booking_status ON public.payments USING btree ("bookingId", "paymentStatus");


--
-- Name: idx_payments_gateway_transaction; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_payments_gateway_transaction ON public.payments USING btree ("paymentGateway", "transactionId");


--
-- Name: idx_payments_user_status; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_payments_user_status ON public.payments USING btree ("userId", "paymentStatus");


--
-- Name: idx_points_user_date; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_points_user_date ON public.points_transactions USING btree ("userId", "transactionDate");


--
-- Name: idx_referrals_code_email; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_referrals_code_email ON public.referrals USING btree ("referralCode", "refereeEmail");


--
-- Name: idx_refresh_tokens_account; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_refresh_tokens_account ON public.refresh_tokens USING btree ("accountId", "accountType");


--
-- Name: idx_token_revocation_account; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_token_revocation_account ON public.token_revocation USING btree ("accountId", "accountType");


--
-- Name: idx_vehicles_availability_category; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_vehicles_availability_category ON public.vehicles USING btree (availability, category);


--
-- Name: idx_vehicles_location_availability; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_vehicles_location_availability ON public.vehicles USING btree (location, availability);


--
-- Name: ix_additional_licenses_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_additional_licenses_id ON public.additional_licenses USING btree (id);


--
-- Name: ix_additional_licenses_licenseNumber; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_additional_licenses_licenseNumber" ON public.additional_licenses USING btree ("licenseNumber");


--
-- Name: ix_additional_licenses_phoneNumber; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_additional_licenses_phoneNumber" ON public.additional_licenses USING btree ("phoneNumber");


--
-- Name: ix_additional_licenses_userId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_additional_licenses_userId" ON public.additional_licenses USING btree ("userId");


--
-- Name: ix_admins_email; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX ix_admins_email ON public.admins USING btree (email);


--
-- Name: ix_admins_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_admins_id ON public.admins USING btree (id);


--
-- Name: ix_admins_roleId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_admins_roleId" ON public.admins USING btree ("roleId");


--
-- Name: ix_admins_status; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_admins_status ON public.admins USING btree (status);


--
-- Name: ix_booking_cancellations_bookingId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX "ix_booking_cancellations_bookingId" ON public.booking_cancellations USING btree ("bookingId");


--
-- Name: ix_booking_cancellations_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_booking_cancellations_id ON public.booking_cancellations USING btree (id);


--
-- Name: ix_booking_car_changes_bookingId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_booking_car_changes_bookingId" ON public.booking_car_changes USING btree ("bookingId");


--
-- Name: ix_booking_car_changes_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_booking_car_changes_id ON public.booking_car_changes USING btree (id);


--
-- Name: ix_booking_extensions_bookingId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_booking_extensions_bookingId" ON public.booking_extensions USING btree ("bookingId");


--
-- Name: ix_booking_extensions_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_booking_extensions_id ON public.booking_extensions USING btree (id);


--
-- Name: ix_booking_history_bookingId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_booking_history_bookingId" ON public.booking_history USING btree ("bookingId");


--
-- Name: ix_booking_history_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_booking_history_id ON public.booking_history USING btree (id);


--
-- Name: ix_booking_history_timestamp; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_booking_history_timestamp ON public.booking_history USING btree ("timestamp");


--
-- Name: ix_booking_reschedules_bookingId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_booking_reschedules_bookingId" ON public.booking_reschedules USING btree ("bookingId");


--
-- Name: ix_booking_reschedules_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_booking_reschedules_id ON public.booking_reschedules USING btree (id);


--
-- Name: ix_bookings_bookingId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX "ix_bookings_bookingId" ON public.bookings USING btree ("bookingId");


--
-- Name: ix_bookings_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bookings_id ON public.bookings USING btree (id);


--
-- Name: ix_bookings_status; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_bookings_status ON public.bookings USING btree (status);


--
-- Name: ix_bookings_userId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_bookings_userId" ON public.bookings USING btree ("userId");


--
-- Name: ix_bookings_vehicleId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_bookings_vehicleId" ON public.bookings USING btree ("vehicleId");


--
-- Name: ix_loyalty_accounts_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_loyalty_accounts_id ON public.loyalty_accounts USING btree (id);


--
-- Name: ix_loyalty_accounts_referralCode; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX "ix_loyalty_accounts_referralCode" ON public.loyalty_accounts USING btree ("referralCode");


--
-- Name: ix_loyalty_accounts_userId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX "ix_loyalty_accounts_userId" ON public.loyalty_accounts USING btree ("userId");


--
-- Name: ix_offers_code; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX ix_offers_code ON public.offers USING btree (code);


--
-- Name: ix_offers_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_offers_id ON public.offers USING btree (id);


--
-- Name: ix_offers_isActive; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_offers_isActive" ON public.offers USING btree ("isActive");


--
-- Name: ix_payments_bookingId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_payments_bookingId" ON public.payments USING btree ("bookingId");


--
-- Name: ix_payments_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_payments_id ON public.payments USING btree (id);


--
-- Name: ix_payments_paymentId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX "ix_payments_paymentId" ON public.payments USING btree ("paymentId");


--
-- Name: ix_payments_paymentStatus; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_payments_paymentStatus" ON public.payments USING btree ("paymentStatus");


--
-- Name: ix_payments_transactionId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_payments_transactionId" ON public.payments USING btree ("transactionId");


--
-- Name: ix_payments_userId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_payments_userId" ON public.payments USING btree ("userId");


--
-- Name: ix_permissions_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_permissions_id ON public.permissions USING btree (id);


--
-- Name: ix_permissions_module; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_permissions_module ON public.permissions USING btree (module);


--
-- Name: ix_permissions_permissionName; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX "ix_permissions_permissionName" ON public.permissions USING btree ("permissionName");


--
-- Name: ix_points_transactions_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_points_transactions_id ON public.points_transactions USING btree (id);


--
-- Name: ix_points_transactions_transactionDate; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_points_transactions_transactionDate" ON public.points_transactions USING btree ("transactionDate");


--
-- Name: ix_points_transactions_type; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_points_transactions_type ON public.points_transactions USING btree (type);


--
-- Name: ix_points_transactions_userId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_points_transactions_userId" ON public.points_transactions USING btree ("userId");


--
-- Name: ix_referrals_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_referrals_id ON public.referrals USING btree (id);


--
-- Name: ix_referrals_refereeEmail; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_referrals_refereeEmail" ON public.referrals USING btree ("refereeEmail");


--
-- Name: ix_referrals_referralCode; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_referrals_referralCode" ON public.referrals USING btree ("referralCode");


--
-- Name: ix_referrals_referrerId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_referrals_referrerId" ON public.referrals USING btree ("referrerId");


--
-- Name: ix_refresh_tokens_accountId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_refresh_tokens_accountId" ON public.refresh_tokens USING btree ("accountId");


--
-- Name: ix_refresh_tokens_accountType; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_refresh_tokens_accountType" ON public.refresh_tokens USING btree ("accountType");


--
-- Name: ix_refresh_tokens_expiresAt; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_refresh_tokens_expiresAt" ON public.refresh_tokens USING btree ("expiresAt");


--
-- Name: ix_refresh_tokens_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_refresh_tokens_id ON public.refresh_tokens USING btree (id);


--
-- Name: ix_refresh_tokens_jti; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX ix_refresh_tokens_jti ON public.refresh_tokens USING btree (jti);


--
-- Name: ix_refresh_tokens_revoked; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_refresh_tokens_revoked ON public.refresh_tokens USING btree (revoked);


--
-- Name: ix_role_permissions_createdByAdminId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_role_permissions_createdByAdminId" ON public.role_permissions USING btree ("createdByAdminId");


--
-- Name: ix_role_permissions_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_role_permissions_id ON public.role_permissions USING btree (id);


--
-- Name: ix_role_permissions_permissionId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_role_permissions_permissionId" ON public.role_permissions USING btree ("permissionId");


--
-- Name: ix_role_permissions_roleId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_role_permissions_roleId" ON public.role_permissions USING btree ("roleId");


--
-- Name: ix_roles_createdByAdminId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_roles_createdByAdminId" ON public.roles USING btree ("createdByAdminId");


--
-- Name: ix_roles_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_roles_id ON public.roles USING btree (id);


--
-- Name: ix_roles_isSystemRole; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_roles_isSystemRole" ON public.roles USING btree ("isSystemRole");


--
-- Name: ix_roles_roleName; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX "ix_roles_roleName" ON public.roles USING btree ("roleName");


--
-- Name: ix_token_revocation_accountId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_token_revocation_accountId" ON public.token_revocation USING btree ("accountId");


--
-- Name: ix_token_revocation_accountType; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_token_revocation_accountType" ON public.token_revocation USING btree ("accountType");


--
-- Name: ix_token_revocation_expiresAt; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_token_revocation_expiresAt" ON public.token_revocation USING btree ("expiresAt");


--
-- Name: ix_token_revocation_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_token_revocation_id ON public.token_revocation USING btree (id);


--
-- Name: ix_token_revocation_jti; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX ix_token_revocation_jti ON public.token_revocation USING btree (jti);


--
-- Name: ix_user_documents_aadharNumber; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_user_documents_aadharNumber" ON public.user_documents USING btree ("aadharNumber");


--
-- Name: ix_user_documents_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_user_documents_id ON public.user_documents USING btree (id);


--
-- Name: ix_user_documents_licenseNumber; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_user_documents_licenseNumber" ON public.user_documents USING btree ("licenseNumber");


--
-- Name: ix_user_documents_userId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX "ix_user_documents_userId" ON public.user_documents USING btree ("userId");


--
-- Name: ix_user_offer_usage_bookingId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_user_offer_usage_bookingId" ON public.user_offer_usage USING btree ("bookingId");


--
-- Name: ix_user_offer_usage_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_user_offer_usage_id ON public.user_offer_usage USING btree (id);


--
-- Name: ix_user_offer_usage_offerId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_user_offer_usage_offerId" ON public.user_offer_usage USING btree ("offerId");


--
-- Name: ix_user_offer_usage_userId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_user_offer_usage_userId" ON public.user_offer_usage USING btree ("userId");


--
-- Name: ix_user_preferences_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_user_preferences_id ON public.user_preferences USING btree (id);


--
-- Name: ix_user_preferences_userId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX "ix_user_preferences_userId" ON public.user_preferences USING btree ("userId");


--
-- Name: ix_user_profiles_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_user_profiles_id ON public.user_profiles USING btree (id);


--
-- Name: ix_user_profiles_userId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX "ix_user_profiles_userId" ON public.user_profiles USING btree ("userId");


--
-- Name: ix_users_email; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX ix_users_email ON public.users USING btree (email);


--
-- Name: ix_users_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_users_id ON public.users USING btree (id);


--
-- Name: ix_users_phone; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX ix_users_phone ON public.users USING btree (phone);


--
-- Name: ix_users_roleId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_users_roleId" ON public.users USING btree ("roleId");


--
-- Name: ix_users_status; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_users_status ON public.users USING btree (status);


--
-- Name: ix_vehicle_features_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_vehicle_features_id ON public.vehicle_features USING btree (id);


--
-- Name: ix_vehicle_features_vehicleId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX "ix_vehicle_features_vehicleId" ON public.vehicle_features USING btree ("vehicleId");


--
-- Name: ix_vehicle_specifications_fuelType; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_vehicle_specifications_fuelType" ON public.vehicle_specifications USING btree ("fuelType");


--
-- Name: ix_vehicle_specifications_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_vehicle_specifications_id ON public.vehicle_specifications USING btree (id);


--
-- Name: ix_vehicle_specifications_vehicleId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX "ix_vehicle_specifications_vehicleId" ON public.vehicle_specifications USING btree ("vehicleId");


--
-- Name: ix_vehicle_testimonials_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_vehicle_testimonials_id ON public.vehicle_testimonials USING btree (id);


--
-- Name: ix_vehicle_testimonials_vehicleId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX "ix_vehicle_testimonials_vehicleId" ON public.vehicle_testimonials USING btree ("vehicleId");


--
-- Name: ix_vehicles_availability; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_vehicles_availability ON public.vehicles USING btree (availability);


--
-- Name: ix_vehicles_brand; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_vehicles_brand ON public.vehicles USING btree (brand);


--
-- Name: ix_vehicles_carId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX "ix_vehicles_carId" ON public.vehicles USING btree ("carId");


--
-- Name: ix_vehicles_category; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_vehicles_category ON public.vehicles USING btree (category);


--
-- Name: ix_vehicles_gpsDeviceId; Type: INDEX; Schema: public; Owner: postgres
--

CREATE UNIQUE INDEX "ix_vehicles_gpsDeviceId" ON public.vehicles USING btree ("gpsDeviceId");


--
-- Name: ix_vehicles_id; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_vehicles_id ON public.vehicles USING btree (id);


--
-- Name: ix_vehicles_location; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX ix_vehicles_location ON public.vehicles USING btree (location);


--
-- Name: additional_licenses additional_licenses_userId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.additional_licenses
    ADD CONSTRAINT "additional_licenses_userId_fkey" FOREIGN KEY ("userId") REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: admins admins_roleId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.admins
    ADD CONSTRAINT "admins_roleId_fkey" FOREIGN KEY ("roleId") REFERENCES public.roles(id);


--
-- Name: booking_cancellations booking_cancellations_bookingId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.booking_cancellations
    ADD CONSTRAINT "booking_cancellations_bookingId_fkey" FOREIGN KEY ("bookingId") REFERENCES public.bookings("bookingId") ON DELETE CASCADE;


--
-- Name: booking_car_changes booking_car_changes_bookingId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.booking_car_changes
    ADD CONSTRAINT "booking_car_changes_bookingId_fkey" FOREIGN KEY ("bookingId") REFERENCES public.bookings("bookingId") ON DELETE CASCADE;


--
-- Name: booking_car_changes booking_car_changes_newCarId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.booking_car_changes
    ADD CONSTRAINT "booking_car_changes_newCarId_fkey" FOREIGN KEY ("newCarId") REFERENCES public.vehicles(id);


--
-- Name: booking_car_changes booking_car_changes_previousCarId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.booking_car_changes
    ADD CONSTRAINT "booking_car_changes_previousCarId_fkey" FOREIGN KEY ("previousCarId") REFERENCES public.vehicles(id);


--
-- Name: booking_extensions booking_extensions_bookingId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.booking_extensions
    ADD CONSTRAINT "booking_extensions_bookingId_fkey" FOREIGN KEY ("bookingId") REFERENCES public.bookings("bookingId") ON DELETE CASCADE;


--
-- Name: booking_history booking_history_bookingId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.booking_history
    ADD CONSTRAINT "booking_history_bookingId_fkey" FOREIGN KEY ("bookingId") REFERENCES public.bookings("bookingId") ON DELETE CASCADE;


--
-- Name: booking_history booking_history_performedBy_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.booking_history
    ADD CONSTRAINT "booking_history_performedBy_fkey" FOREIGN KEY ("performedBy") REFERENCES public.users(id);


--
-- Name: booking_reschedules booking_reschedules_bookingId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.booking_reschedules
    ADD CONSTRAINT "booking_reschedules_bookingId_fkey" FOREIGN KEY ("bookingId") REFERENCES public.bookings("bookingId") ON DELETE CASCADE;


--
-- Name: bookings bookings_userId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bookings
    ADD CONSTRAINT "bookings_userId_fkey" FOREIGN KEY ("userId") REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: bookings bookings_vehicleId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.bookings
    ADD CONSTRAINT "bookings_vehicleId_fkey" FOREIGN KEY ("vehicleId") REFERENCES public.vehicles(id) ON DELETE RESTRICT;


--
-- Name: loyalty_accounts loyalty_accounts_userId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.loyalty_accounts
    ADD CONSTRAINT "loyalty_accounts_userId_fkey" FOREIGN KEY ("userId") REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: payments payments_bookingId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.payments
    ADD CONSTRAINT "payments_bookingId_fkey" FOREIGN KEY ("bookingId") REFERENCES public.bookings("bookingId") ON DELETE RESTRICT;


--
-- Name: payments payments_userId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.payments
    ADD CONSTRAINT "payments_userId_fkey" FOREIGN KEY ("userId") REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: points_transactions points_transactions_userId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.points_transactions
    ADD CONSTRAINT "points_transactions_userId_fkey" FOREIGN KEY ("userId") REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: referrals referrals_referrerId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.referrals
    ADD CONSTRAINT "referrals_referrerId_fkey" FOREIGN KEY ("referrerId") REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: role_permissions role_permissions_createdByAdminId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.role_permissions
    ADD CONSTRAINT "role_permissions_createdByAdminId_fkey" FOREIGN KEY ("createdByAdminId") REFERENCES public.admins(id) ON DELETE SET NULL;


--
-- Name: role_permissions role_permissions_permissionId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.role_permissions
    ADD CONSTRAINT "role_permissions_permissionId_fkey" FOREIGN KEY ("permissionId") REFERENCES public.permissions(id) ON DELETE CASCADE;


--
-- Name: role_permissions role_permissions_roleId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.role_permissions
    ADD CONSTRAINT "role_permissions_roleId_fkey" FOREIGN KEY ("roleId") REFERENCES public.roles(id) ON DELETE CASCADE;


--
-- Name: roles roles_createdByAdminId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.roles
    ADD CONSTRAINT "roles_createdByAdminId_fkey" FOREIGN KEY ("createdByAdminId") REFERENCES public.admins(id) ON DELETE SET NULL;


--
-- Name: user_documents user_documents_userId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_documents
    ADD CONSTRAINT "user_documents_userId_fkey" FOREIGN KEY ("userId") REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: user_offer_usage user_offer_usage_bookingId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_offer_usage
    ADD CONSTRAINT "user_offer_usage_bookingId_fkey" FOREIGN KEY ("bookingId") REFERENCES public.bookings("bookingId") ON DELETE CASCADE;


--
-- Name: user_offer_usage user_offer_usage_offerId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_offer_usage
    ADD CONSTRAINT "user_offer_usage_offerId_fkey" FOREIGN KEY ("offerId") REFERENCES public.offers(id) ON DELETE CASCADE;


--
-- Name: user_offer_usage user_offer_usage_userId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_offer_usage
    ADD CONSTRAINT "user_offer_usage_userId_fkey" FOREIGN KEY ("userId") REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: user_preferences user_preferences_userId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_preferences
    ADD CONSTRAINT "user_preferences_userId_fkey" FOREIGN KEY ("userId") REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: user_profiles user_profiles_userId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.user_profiles
    ADD CONSTRAINT "user_profiles_userId_fkey" FOREIGN KEY ("userId") REFERENCES public.users(id) ON DELETE CASCADE;


--
-- Name: users users_roleId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT "users_roleId_fkey" FOREIGN KEY ("roleId") REFERENCES public.roles(id);


--
-- Name: vehicle_features vehicle_features_vehicleId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.vehicle_features
    ADD CONSTRAINT "vehicle_features_vehicleId_fkey" FOREIGN KEY ("vehicleId") REFERENCES public.vehicles(id) ON DELETE CASCADE;


--
-- Name: vehicle_specifications vehicle_specifications_vehicleId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.vehicle_specifications
    ADD CONSTRAINT "vehicle_specifications_vehicleId_fkey" FOREIGN KEY ("vehicleId") REFERENCES public.vehicles(id) ON DELETE CASCADE;


--
-- Name: vehicle_testimonials vehicle_testimonials_vehicleId_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.vehicle_testimonials
    ADD CONSTRAINT "vehicle_testimonials_vehicleId_fkey" FOREIGN KEY ("vehicleId") REFERENCES public.vehicles(id) ON DELETE CASCADE;


--
-- PostgreSQL database dump complete
--

\unrestrict 7bAjvsefr6250lHK8xMosk5dSiBTDYaKgxprhs6UQnUC7JmPnGySYtmTe0dHFjK

