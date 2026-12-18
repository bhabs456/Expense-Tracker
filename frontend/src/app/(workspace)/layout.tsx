import type { ReactNode } from "react";
import { WorkspaceProvider } from "@/components/layouts/WorkspaceProvider";
import { WorkspaceShell } from "@/components/layouts/WorkspaceShell";
export const dynamic = "force-dynamic";
export default function WorkspaceLayout({ children }: { children: ReactNode }) {
  return (
    <WorkspaceProvider>
      <WorkspaceShell environment={process.env.APP_ENV}>
        {children}
      </WorkspaceShell>
    </WorkspaceProvider>
  );
}
