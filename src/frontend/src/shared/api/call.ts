import { ProblemError, toProblem } from "./problem";

/** Throws the problem details of a failed response as a ProblemError. */
export function fail(error: unknown, response: Response): never {
  throw new ProblemError(toProblem(error, response.status));
}

/** Network failures and unexpected exceptions also surface as a ProblemError (generic message). */
export function guarded<TInput, TOutput>(call: (input: TInput) => Promise<TOutput>) {
  return async (input: TInput): Promise<TOutput> => {
    try {
      return await call(input);
    } catch (error) {
      if (error instanceof ProblemError) throw error;
      throw new ProblemError({ status: 0, code: "network", errors: {} });
    }
  };
}
