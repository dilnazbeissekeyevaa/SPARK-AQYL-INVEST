// Same-origin proxy: the browser always calls /api/*, the Next.js server forwards to FastAPI.
// No CORS problems, and BACKEND_URL is read at runtime (works in Docker and locally).
export const dynamic = "force-dynamic";

const BACKEND = (process.env.BACKEND_URL || "http://localhost:8000").replace(/\/$/, "");

async function proxy(req, { params }) {
  const path = (params.path || []).join("/");
  const url = `${BACKEND}/api/${path}${new URL(req.url).search}`;
  const headers = {};
  for (const h of ["content-type", "authorization"]) {
    const v = req.headers.get(h);
    if (v) headers[h] = v;
  }
  const init = { method: req.method, headers, cache: "no-store" };
  if (!["GET", "HEAD"].includes(req.method)) init.body = await req.text();

  try {
    const res = await fetch(url, init);
    const body = await res.text();
    return new Response(body, {
      status: res.status,
      headers: { "content-type": res.headers.get("content-type") || "application/json" },
    });
  } catch (err) {
    return Response.json(
      {
        detail: `Backend is not reachable at ${BACKEND}. Start it with: cd backend && uvicorn app.main:app --reload`,
        code: "BACKEND_DOWN",
      },
      { status: 502 }
    );
  }
}

export const GET = proxy;
export const POST = proxy;
export const PUT = proxy;
export const DELETE = proxy;
