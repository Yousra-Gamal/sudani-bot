import { NextResponse } from "next/server";

export async function POST(req: Request) {
  try {
    const { sessionId, rating, turn } = await req.json();
    await fetch(`${process.env.BACKEND_URL}/feedback`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "x-api-key": process.env.BACKEND_API_KEY ?? "",
        "ngrok-skip-browser-warning": "true",
      },
      body: JSON.stringify({ session_id: sessionId, rating, turn }),
    });
  } catch {}
  return NextResponse.json({ ok: true });
}