"use server";

import { cookies } from "next/headers";
import { loginRequest, registerRequest } from "@/lib/auth";

export async function loginAction(formData: FormData) {
  const username = String(formData.get("username") ?? "");
  const password = String(formData.get("password") ?? "");
  try {
    const tokens = await loginRequest(username, password);
    const store = await cookies();
    store.set("oq_access_token", tokens.access_token, {
      httpOnly: true,
      secure: process.env.NODE_ENV === "production",
      sameSite: "lax",
      path: "/",
      maxAge: 60 * 30,
    });
    store.set("oq_refresh_token", tokens.refresh_token, {
      httpOnly: true,
      secure: process.env.NODE_ENV === "production",
      sameSite: "lax",
      path: "/",
      maxAge: 60 * 60 * 24 * 7,
    });
    return { ok: true };
  } catch (e) {
    return { error: e instanceof Error ? e.message : "Login failed" };
  }
}

export async function registerAction(formData: FormData) {
  const username = String(formData.get("username") ?? "");
  const email = String(formData.get("email") ?? "");
  const password = String(formData.get("password") ?? "");
  try {
    await registerRequest(username, email, password);
    const tokens = await loginRequest(username, password);
    const store = await cookies();
    store.set("oq_access_token", tokens.access_token, {
      httpOnly: true, secure: process.env.NODE_ENV === "production",
      sameSite: "lax", path: "/", maxAge: 60 * 30,
    });
    store.set("oq_refresh_token", tokens.refresh_token, {
      httpOnly: true, secure: process.env.NODE_ENV === "production",
      sameSite: "lax", path: "/", maxAge: 60 * 60 * 24 * 7,
    });
    return { ok: true };
  } catch (e) {
    return { error: e instanceof Error ? e.message : "Registration failed" };
  }
}

export async function logoutAction() {
  const store = await cookies();
  store.delete("oq_access_token");
  store.delete("oq_refresh_token");
}
