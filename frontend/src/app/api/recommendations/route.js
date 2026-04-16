function jsonResponse(body, status) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

export async function POST(request) {
  try {
    const payload = await request.json();
    const backendBase = (process.env.BACKEND_URL || "http://127.0.0.1:8000").replace(/\/+$/, "");
    if (backendBase.includes("streamlit.app")) {
      return jsonResponse(
        {
          error:
            "BACKEND_URL must be a FastAPI server (POST /recommendations). For the hosted Streamlit app, set NEXT_PUBLIC_STREAMLIT_APP_URL and use the site button that opens Streamlit.",
        },
        400,
      );
    }

    const response = await fetch(`${backendBase}/recommendations`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
      cache: "no-store",
    });

    const text = await response.text();
    let data;
    try {
      data = JSON.parse(text);
    } catch {
      return jsonResponse(
        {
          error:
            "Backend returned non-JSON (often HTML). Point BACKEND_URL at FastAPI, or use NEXT_PUBLIC_STREAMLIT_APP_URL for Streamlit.",
        },
        502,
      );
    }
    return new Response(JSON.stringify(data), {
      status: response.status,
      headers: { "Content-Type": "application/json" },
    });
  } catch {
    return jsonResponse({ error: "Failed to connect to backend service." }, 500);
  }
}
