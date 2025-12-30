/**
 * Type definitions
 */

export enum UserRole {
  APPLICANT = 'applicant',
  CREDIT_DEPT = 'credit_dept',
  INTERNAL_AUDIT = 'internal_audit',
  COO = 'coo',
  OPERATIONS = 'operations',
  MANAGING_DIRECTOR = 'managing_director',
}

export enum ApplicationStatus {
  DRAFT = 'draft',
  PENDING_PAYMENT = 'pending_payment',
  PENDING_REVIEW = 'pending_review',
  CREDIT_REVIEW = 'credit_review',
  INTERNAL_AUDIT_REVIEW = 'internal_audit_review',
  COO_REVIEW = 'coo_review',
  OPERATIONS_REVIEW = 'operations_review',
  MD_APPROVAL = 'md_approval',
  APPROVED = 'approved',
  DECLINED = 'declined',
  FLAGGED = 'flagged',
}

export enum ApplicationType {
  INTERNAL = 'internal',
  EXTERNAL = 'external',
}

export enum AccountType {
  SAVINGS = 'savings',
  CURRENT = 'current',
  FIXED_DEPOSIT = 'fixed_deposit',
}

export enum LoanPurpose {
  BUSINESS = 'business',
  PERSONAL = 'personal',
  EDUCATION = 'education',
  MEDICAL = 'medical',
  OTHER = 'other',
}

export enum PaymentStatus {
  PENDING = 'pending',
  PAID = 'paid',
  FAILED = 'failed',
  REFUNDED = 'refunded',
}

export interface User {
  id: string;
  email: string;
  full_name: string;
  phone?: string;
  role: UserRole;
  is_active: boolean;
  created_at: string;
}

export interface LoanApplication {
  id: string;
  application_number: string;
  user_id: string;
  application_type: ApplicationType;
  status: ApplicationStatus;
  payment_status: PaymentStatus;
  passport_photo?: string;
  name: string;
  ministry?: string;
  employee_id?: string;
  bvn: string;
  nin: string;
  nin_photo?: string;
  phone: string;
  address: string;
  signature?: string;
  amount: number;
  period: number;
  months_to_deduct?: string;
  payment_slip?: string;
  interest_rate?: number;
  ymfb_account_number?: string;
  other_bank_account?: string;
  account_type?: AccountType;
  account_balance?: number;
  date_opened?: string;
  purpose: LoanPurpose;
  guarantor_id?: string;
  accepted_terms: boolean;
  decline_reason?: string;
  review_notes?: string;
  reviewed_by?: string;
  approved_amount?: number;
  created_at: string;
  updated_at?: string;
  submitted_at?: string;
}

export interface Guarantor {
  id: string;
  name: string;
  known_for: string;
  employee_id?: string;
  bvn: string;
  phone: string;
  address: string;
  organization?: string;
  position?: string;
  basic_salary?: number;
  allowances?: number;
  other_income?: number;
  signature?: string;
  accepted_terms: boolean;
  created_at: string;
}

