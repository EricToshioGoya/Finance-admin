import { useEffect } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import i18n, { changeLocale } from "../../i18n";
import { api, setCsrfToken } from "../../shared/api/client";
import { fail, guarded } from "../../shared/api/call";
import type { ProblemError } from "../../shared/api/problem";
import type { components } from "../../shared/api/schema";
import { setTheme } from "../../shared/theme/theme";

export type Session = components["schemas"]["SessionOut"];
type SignUpInput = components["schemas"]["SignUpRequest"];
type LoginInput = components["schemas"]["LoginRequest"];
type ResetConfirmInput = components["schemas"]["PasswordResetConfirm"];
type PreferencesInput = components["schemas"]["PreferencesPatch"];

export const SESSION_KEY = ["session"] as const;

// Every query and mutation error is a ProblemError (thrown by `fail`).
declare module "@tanstack/react-query" {
  interface Register {
    defaultError: ProblemError;
  }
}

/** Current session from `GET /auth/me`; `null` when there is none (401). */
export function useSession() {
  return useQuery({
    queryKey: SESSION_KEY,
    queryFn: guarded(async (): Promise<Session | null> => {
      const { data, error, response } = await api.GET("/api/v1/auth/me");
      if (response.status === 401) {
        setCsrfToken(null);
        return null;
      }
      if (data === undefined) fail(error, response);
      setCsrfToken(data.csrfToken);
      return data;
    }),
    staleTime: 60_000,
    retry: false,
  });
}

function useSessionMutation<TInput>(call: (input: TInput) => Promise<Session>) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: guarded(call),
    onSuccess: (session: Session) => {
      setCsrfToken(session.csrfToken);
      queryClient.setQueryData(SESSION_KEY, session);
    },
  });
}

/** RF-01.1, RF-01.6: sign-up creates the account and starts a session. */
export function useSignUp() {
  return useSessionMutation(async (body: SignUpInput) => {
    const { data, error, response } = await api.POST("/api/v1/auth/sign-up", { body });
    return data ?? fail(error, response);
  });
}

/** RF-01.3: correct credentials start a session. */
export function useLogin() {
  return useSessionMutation(async (body: LoginInput) => {
    const { data, error, response } = await api.POST("/api/v1/auth/login", { body });
    return data ?? fail(error, response);
  });
}

/** RF-20.2: a valid link updates the password and starts a new session. */
export function useConfirmPasswordReset() {
  return useSessionMutation(async (body: ResetConfirmInput) => {
    const { data, error, response } = await api.POST("/api/v1/auth/password-reset/confirm", { body });
    return data ?? fail(error, response);
  });
}

/** RF-20.1: the answer is the same whether or not the e-mail is registered. */
export function useRequestPasswordReset() {
  return useMutation({
    mutationFn: guarded(async (email: string) => {
      const { error, response } = await api.POST("/api/v1/auth/password-reset", { body: { email } });
      if (!response.ok) fail(error, response);
    }),
  });
}

/** RF-01.5: logout ends the session. */
export function useLogout() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: guarded(async () => {
      const { error, response } = await api.POST("/api/v1/auth/logout");
      if (!response.ok && response.status !== 401) fail(error, response);
    }),
    onSettled: () => {
      setCsrfToken(null);
      queryClient.setQueryData(SESSION_KEY, null);
    },
  });
}

/** RF-17.3, RF-19.2: saves the language and/or theme as preferences of the signed-in user. */
export function useSavePreferences() {
  return useSessionMutation(async (body: PreferencesInput) => {
    const { data, error, response } = await api.PATCH("/api/v1/auth/me/preferences", { body });
    return data ?? fail(error, response);
  });
}

/**
 * RF-17.3, RF-19.2: applies the saved preferences whenever the session brings them (login,
 * reload, a change made on another device). A user without a saved theme keeps the browser one.
 */
export function usePreferencesSync() {
  const { data } = useSession();
  const language = data?.user.language;
  const theme = data?.user.theme;
  useEffect(() => {
    if (language !== undefined && language !== i18n.language) void changeLocale(language);
  }, [language]);
  useEffect(() => {
    if (theme) setTheme(theme);
  }, [theme]);
}
