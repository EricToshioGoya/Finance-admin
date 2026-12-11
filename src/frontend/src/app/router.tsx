import { createBrowserRouter } from "react-router";
import { AppShell } from "./AppShell";
import { HomePage } from "../pages/HomePage";
import { NotFoundPage } from "../pages/NotFoundPage";

// Authentication routes (sign-up, login, password recovery) arrive with #61.
export const routes = [
  {
    element: <AppShell />,
    children: [
      { index: true, element: <HomePage /> },
      { path: "*", element: <NotFoundPage /> },
    ],
  },
];

export const router = createBrowserRouter(routes);
