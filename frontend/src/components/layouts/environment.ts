export type EnvironmentTone = "development" | "test";

export type EnvironmentBadgeInfo = {
  label: string;
  detail: string;
  tone: EnvironmentTone;
};

export function environmentBadge(
  environment?: string,
): EnvironmentBadgeInfo | null {
  if (environment === "development") {
    return {
      label: "DEVELOPMENT",
      detail: "Safe development data",
      tone: "development",
    };
  }
  if (environment === "test") {
    return {
      label: "TEST ENVIRONMENT",
      detail: "Testing data only",
      tone: "test",
    };
  }
  return null;
}
