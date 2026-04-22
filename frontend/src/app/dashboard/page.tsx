import type { ResolvingMetadata, Viewport } from "next";
import { getSession } from "@/lib/auth";
import { redirect } from "next/navigation";
import { ProjectsDashboard } from "@/components/dashboard/ProjectsDashboard";

export const metadata = {
  title: "Dashboard - VideoForge",
  description: "Manage your video projects",
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
};

export default async function DashboardPage() {
  const session = await getSession();
  
  if (!session) {
    redirect("/login");
  }

  return <ProjectsDashboard user={session.user} />;
}
