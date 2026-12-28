"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { logoutAction } from "@/app/(auth)/login/actions";

const NAV = [
  { href: "/dashboard", label: "Dashboard" },
  { href: "/stocks", label: "Stocks" },
  { href: "/backtesting", label: "Backtesting" },
];

export function AppShell({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  const router = useRouter();

  async function onLogout() {
    await logoutAction();
    router.push("/login");
  }

  return (
    <div className="flex min-h-screen">
      <aside className="flex w-56 flex-col border-r border-zinc-800 bg-zinc-900/50 p-4">
        <Link href="/dashboard" className="text-lg font-semibold text-emerald-400">OpenQuant</Link>
        <nav className="mt-6 flex-1 space-y-1">
          {NAV.map((n) => (
            <Link key={n.href} href={n.href}
              className={`block rounded-lg px-3 py-2 text-sm ${
                pathname.startsWith(n.href) ? "bg-zinc-800 text-zinc-100" : "text-zinc-400 hover:bg-zinc-800/50"
              }`}>
              {n.label}
            </Link>
          ))}
        </nav>
        <button onClick={onLogout} className="rounded-lg px-3 py-2 text-left text-sm text-zinc-500 hover:bg-zinc-800 hover:text-zinc-300">
          Sign out
        </button>
      </aside>
      <main className="flex-1">{children}</main>
    </div>
  );
}
