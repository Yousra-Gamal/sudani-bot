import { NextResponse } from "next/server";

export const maxDuration = 60;

export async function POST(req: Request) {
  try {
    const { message, sessionId } = await req.json();
    if (!message || !sessionId) {
      return NextResponse.json({ reply: "الرسالة غير صالحة." }, { status: 400 });
    }
    const res = await fetch(`${process.env.BACKEND_URL}/chat`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "x-api-key": process.env.BACKEND_API_KEY ?? "",
        "ngrok-skip-browser-warning": "true",
      },
      body: JSON.stringify({ session_id: sessionId, message }),
    });
    if (!res.ok) throw new Error(String(res.status));
    const data = await res.json();
    return NextResponse.json({ reply: data.reply, turn: data.turn });
  } catch (e) {
    return NextResponse.json({
      reply: "خطأ: " + String(e) + " | URL=" + (process.env.BACKEND_URL ?? "غير موجود"),
    });
  }
}