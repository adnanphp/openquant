"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { registerAction } from "../login/actions";

export default function RegisterPage() {
  const router = useRouter();
  const [error, setError] = useState<string | null>(null);
  const [pending, setPending] = useState(false);

  async function onSubmit(formData: FormData) {
    setPending(true);
    setError(null);
    const result = await registerAction(formData);
    setPending(false);
    if (result?.error) setError(result.error);
    else router.push("/dashboard");
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-zinc-950">
      <form action={onSubmit} className="w-full max-w-sm space-y-4 rounded-xl border border-zinc-800 bg-zinc-900 p-8">
        <h1 className="text-xl font-semibold text-zinc-100">Create account</h1>
        <input name="username" placeholder="Username" required
          className="w-full rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-2 text-zinc-100" />
        <input name="email" type="email" placeholder="Email" required
          className="w-full rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-2 text-zinc-100" />
        <input name="password" type="password" placeholder="Password" required
          className="w-full rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-2 text-zinc-100" />
        {error && <p className="text-sm text-red-400">{error}</p>}
        <button type="submit" disabled={pending}
          className="w-full rounded-lg bg-emerald-600 px-4 py-2 font-medium text-white hover:bg-emerald-500 disabled:opacity-50">
          {pending ? "Creating…" : "Register"}
        </button>
        <p className="text-center text-sm text-zinc-500">
          Have an account? <a href="/login" className="text-emerald-400 hover:underline">Sign in</a>
        </p>
      </form>
    </div>
  );
}
