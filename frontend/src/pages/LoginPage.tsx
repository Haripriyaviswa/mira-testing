import { zodResolver } from "@hookform/resolvers/zod";
import { LogIn } from "lucide-react";
import { useState } from "react";
import { useForm } from "react-hook-form";
import { useLocation, useNavigate } from "react-router-dom";
import { Alert } from "../components/common/Alert";
import { Button } from "../components/common/Button";
import { PasswordField } from "../components/forms/PasswordField";
import { TextField } from "../components/forms/TextField";
import { useAuth } from "../features/auth/AuthContext";
import { loginSchema, type LoginForm } from "../features/auth/schemas";
import { getErrorMessage } from "../utils/errors";

export default function LoginPage() {
  const { login, sessionExpired } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [serverError, setServerError] = useState<string | null>(null);

  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
  } = useForm<LoginForm>({ resolver: zodResolver(loginSchema), defaultValues: { email: "", password: "" } });

  const onSubmit = async (values: LoginForm) => {
    setServerError(null);
    try {
      await login(values.email, values.password);
      const from = (location.state as { from?: { pathname: string } } | null)?.from?.pathname ?? "/";
      navigate(from, { replace: true });
    } catch (error) {
      setServerError(getErrorMessage(error, "Could not sign in. Please try again."));
    }
  };

  return (
    <div>
      <h2 className="text-2xl font-bold tracking-tight text-ink">Sign in</h2>
      <p className="mt-1 text-sm text-ink-soft">Use your hospital email and password.</p>

      <form onSubmit={handleSubmit(onSubmit)} noValidate className="mt-8 space-y-5">
        {sessionExpired && !serverError && <Alert tone="info">Your session ended. Sign in again to continue.</Alert>}
        {serverError && <Alert>{serverError}</Alert>}

        <TextField
          label="Email"
          type="email"
          autoComplete="username"
          placeholder="name@hospital.org"
          error={errors.email?.message}
          {...register("email")}
        />
        <PasswordField label="Password" autoComplete="current-password" error={errors.password?.message} {...register("password")} />

        <Button type="submit" loading={isSubmitting} icon={<LogIn className="h-4 w-4" />} className="w-full py-2.5">
          {isSubmitting ? "Signing in" : "Sign in"}
        </Button>
      </form>

      <p className="mt-6 text-sm text-ink-mute">Forgot your password? Ask a hospital administrator to reset your account.</p>
    </div>
  );
}
