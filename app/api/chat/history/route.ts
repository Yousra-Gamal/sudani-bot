import { NextResponse } from "next/server";

export async function GET(req: Request) {
  try {
    const { searchParams } = new URL(req.url);
    const sessionId = searchParams.get("sessionId");

    if (!sessionId || sessionId.length > 64) {
      return NextResponse.json(
        { error: "Invalid session ID" },
        { status: 400 }
      );
    }

    const res = await fetch(
      `${process.env.BACKEND_URL}/chat/history?session_id=${encodeURIComponent(sessionId)}`,
      {
        method: "GET",
        headers: {
          "x-api-key": process.env.BACKEND_API_KEY ?? "",
          "ngrok-skip-browser-warning": "true",
        },
        cache: "no-store",
      }
    );

    if (!res.ok) {
    const errorText = await res.text();

    console.error("Backend status:", res.status);
    console.error("Backend response:", errorText);

    return NextResponse.json(
        {
        error: "Backend history request failed",
        status: res.status,
        details: errorText,
        },
        { status: res.status }
    );
    }

    const data = await res.json();

    return NextResponse.json(data);

  } catch (error) {
    console.error("History API error:", error);

    return NextResponse.json(
      { error: "Failed to load conversation history" },
      { status: 500 }
    );
  }
}