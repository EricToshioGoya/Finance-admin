import { createBrowserRouter } from "react-router";
import { AppShell } from "./AppShell";
import { AuthLayout } from "../features/auth/AuthLayout";
import { ForgotPasswordPage } from "../features/auth/ForgotPasswordPage";
import { PublicOnly, RequireSession } from "../features/auth/guards";
import { LoginPage } from "../features/auth/LoginPage";
import { ResetPasswordPage } from "../features/auth/ResetPasswordPage";
import { SignUpPage } from "../features/auth/SignUpPage";
import { CategoriesPage } from "../features/categories/CategoriesPage";
import { EntriesPage } from "../features/entries/EntriesPage";
import { HomePage } from "../pages/HomePage";
import { NotFoundPage } from "../pages/NotFoundPage";

export const routes = [
  {
    element: <AuthLayout />,
    children: [
      {
        element: <PublicOnly />,
        children: [
          { path: "login", element: <LoginPage /> },
          { path: "sign-up", element: <SignUpPage /> },
        ],
      },
      // Reachable with or without a session: the link comes by e-mail (RF-20).
      { path: "forgot-password", element: <ForgotPasswordPage /> },
      { path: "reset-password", element: <ResetPasswordPage /> },
    ],
  },
  {
    element: <RequireSession />,
    children: [
      {
        element: <AppShell />,
        children: [
          { index: true, element: <HomePage /> },
          { path: "entries", element: <EntriesPage /> },
          { path: "categories", element: <CategoriesPage /> },
          { path: "*", element: <NotFoundPage /> },
        ],
      },
    ],
  },
];

export const router = createBrowserRouter(routes);
