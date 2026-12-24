import {
  Activity, BedDouble, Building2, CalendarDays, ClipboardList, CreditCard, FileText, FlaskConical,
  LayoutDashboard, type LucideIcon, Pill, Settings, ShieldCheck, Siren, Stethoscope, UserCog,
  Users, UsersRound, Bell, BarChart3, Hospital,
} from "lucide-react";

export interface NavItem {
  label: string;
  to: string;
  icon: LucideIcon;
  /** User needs at least one of these. Omit for items every signed-in user sees. */
  anyOf?: string[];
  /** Items appear only once their module exists, so there are no dead links. */
  implemented: boolean;
  phase: number;
}

/**
 * Full sidebar from the specification. Modules flip to `implemented: true` (and get a
 * route in AppRoutes.tsx) as their phase is built.
 */
export const NAV_ITEMS: NavItem[] = [
  { label: "Dashboard", to: "/", icon: LayoutDashboard, implemented: true, phase: 1 },
  { label: "Patients", to: "/patients", icon: Users, anyOf: ["patients.view"], implemented: false, phase: 3 },
  { label: "Doctors", to: "/doctors", icon: Stethoscope, anyOf: ["doctors.view"], implemented: false, phase: 3 },
  { label: "Departments", to: "/departments", icon: Building2, anyOf: ["departments.view"], implemented: false, phase: 2 },
  { label: "Appointments", to: "/appointments", icon: CalendarDays, anyOf: ["appointments.view"], implemented: false, phase: 4 },
  { label: "Consultations", to: "/consultations", icon: ClipboardList, anyOf: ["medical_records.view"], implemented: false, phase: 5 },
  { label: "Medical Records", to: "/medical-records", icon: FileText, anyOf: ["medical_records.view"], implemented: false, phase: 5 },
  { label: "Prescriptions", to: "/prescriptions", icon: Activity, anyOf: ["prescriptions.view"], implemented: false, phase: 5 },
  { label: "Pharmacy", to: "/pharmacy", icon: Pill, anyOf: ["pharmacy.view"], implemented: false, phase: 6 },
  { label: "Laboratory", to: "/laboratory", icon: FlaskConical, anyOf: ["laboratory.view"], implemented: false, phase: 6 },
  { label: "Wards and Beds", to: "/wards", icon: BedDouble, anyOf: ["beds.view"], implemented: false, phase: 7 },
  { label: "Admissions", to: "/admissions", icon: Hospital, anyOf: ["admissions.view"], implemented: false, phase: 7 },
  { label: "Billing", to: "/billing", icon: CreditCard, anyOf: ["billing.view"], implemented: false, phase: 8 },
  { label: "Staff", to: "/staff", icon: UsersRound, anyOf: ["staff.view"], implemented: false, phase: 9 },
  { label: "Emergency", to: "/emergency", icon: Siren, anyOf: ["emergency.view"], implemented: false, phase: 9 },
  { label: "Reports", to: "/reports", icon: BarChart3, anyOf: ["reports.view"], implemented: false, phase: 10 },
  { label: "Notifications", to: "/notifications", icon: Bell, anyOf: ["notifications.view"], implemented: false, phase: 11 },
  { label: "User Management", to: "/users", icon: UserCog, anyOf: ["users.view", "users.manage"], implemented: true, phase: 1 },
  { label: "Roles and Permissions", to: "/roles", icon: ShieldCheck, anyOf: ["roles.view", "roles.manage"], implemented: true, phase: 1 },
  { label: "Settings", to: "/settings", icon: Settings, anyOf: ["settings.manage"], implemented: false, phase: 2 },
];

export function visibleNavItems(canAny: (permissions: string[]) => boolean): NavItem[] {
  return NAV_ITEMS.filter((item) => item.implemented && (!item.anyOf || canAny(item.anyOf)));
}
