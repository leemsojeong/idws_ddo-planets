import { useState } from "react";
import { createRoot } from "react-dom/client";
import "./index.css";
import { Chat } from "./Chat";
import { LoginForm } from "@/components/login-form";

function App() {
  const [loggedIn, setLoggedIn] = useState(false);

  async function handleLogin(email: string, password: string) {
    let response: Response;
    try {
      response = await fetch("http://127.0.0.1:8080/login", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password }),
      });
    } catch {
      throw new Error("백엔드에 연결할 수 없습니다.");
    }

    const result = await response.json().catch(() => null);
    if (!response.ok || !result?.success) {
      throw new Error(result?.detail ?? "로그인에 실패했습니다.");
    }

    setLoggedIn(true);
  }

  if (!loggedIn) {
    return (
      <div className="flex min-h-svh w-full items-center justify-center p-6 md:p-10">
        <div className="w-full max-w-sm">
          <LoginForm onLogin={handleLogin} />
        </div>
      </div>
    );
  }

  return (
    <main style={{ display: "flex", flexDirection: "column", height: "calc(100dvh - 16px)", maxWidth: 760, marginInline: "auto", paddingInline: 12, boxSizing: "border-box", fontFamily: "system-ui, sans-serif" }}>
      <h1>내비서</h1>
      <Chat />
    </main>
  );
}

createRoot(document.getElementById("root")!).render(<App />);
