export interface RoleSummary {
  id: number;
  name: string;
}

export interface Permission {
  id: number;
  code: string;
  description: string | null;
}

export interface Role {
  id: number;
  name: string;
  description: string | null;
  is_system: boolean;
  permissions: Permission[];
}

export interface User {
  id: number;
  email: string;
  full_name: string;
  is_active: boolean;
  roles: RoleSummary[];
  last_login_at: string | null;
  created_at: string;
}

export interface CurrentUser extends User {
  permissions: string[];
}

export interface Page<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  expires_in: number;
}

export interface UserListParams {
  page: number;
  page_size: number;
  search?: string;
  is_active?: boolean;
}

export interface UserCreateInput {
  email: string;
  full_name: string;
  password: string;
  role_ids: number[];
}

export interface UserUpdateInput {
  email?: string;
  full_name?: string;
  role_ids?: number[];
}
