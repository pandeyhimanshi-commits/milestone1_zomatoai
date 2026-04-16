export async function POST(request) {
  try {
    const payload = await request.json();
    const backendBase = process.env.BACKEND_URL || "http://127.0.0.1:8000";
    const response = await fetch(`${backendBase}/recommendations`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
      cache: "no-store",
    });

    const data = await response.json();
    return new Response(JSON.stringify(data), {
      status: response.status,
      headers: { "Content-Type": "application/json" },
    });
  } catch {
    return new Response(JSON.stringify({ error: "Failed to connect to backend service." }), {
      status: 500,
      headers: { "Content-Type": "application/json" },
    });
  }
}
