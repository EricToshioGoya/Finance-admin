import { Navigate, Outlet, useLocation } from "react-router";
import { useSession } from "./session";

/** Authenticated area: without a session, go to the login page. */
export function RequireSession() {
  const { data, isPending } = useSession();
  const location = useLocation();
  if (isPending) return null;
  if (!data) return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  return <Outlet />;
}

/** Public-only pages (login, sign-up): with a session, go home. */
export function PublicOnly() {
  const { data, isPending } = useSession();
  if (isPending) return null;
  if (data) return <Navigate to="/" replace />;
  return <Outlet />;
}
