
"use client";

import { useState } from "react";

export default function Home() {
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  const checkBackend = async () => {
    try {
      setLoading(true);

      const apiUrl = process.env.NEXT_PUBLIC_API_URL;

      const response = await fetch(`${apiUrl}/health`);

      if (!response.ok) {
        throw new Error("Backend request failed");
      }

      const data = await response.json();

      setMessage(data.message);
    } catch (error) {
      setMessage("Unable to connect to backend");
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="min-h-screen flex flex-col items-center justify-center gap-6">
      <h1 className="text-3xl font-bold">
        AI Knowledge Assistant
      </h1>

      <button
        onClick={checkBackend}
        disabled={loading}
        className="bg-blue-600 text-white px-6 py-3 rounded-lg"
      >
        {loading ? "Connecting..." : "Check Backend"}
      </button>

      {message && (
        <p className="text-lg">{message}</p>
      )}
    </main>
  );
}
