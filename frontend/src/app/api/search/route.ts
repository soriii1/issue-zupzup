// 브라우저의 검색 요청을 파이썬 검색 서버(search_server.py)로 넘긴다.
const SEARCH_URL = process.env.SEARCH_URL ?? "http://127.0.0.1:8000/search";

export async function POST(request: Request) {
  try {
    const response = await fetch(SEARCH_URL, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: await request.text(),
      signal: AbortSignal.timeout(4000),
    });
    return Response.json(await response.json(), { status: response.status });
  } catch {
    // 서버가 꺼져 있으면 화면이 글자 겹침 방식으로 대신 찾는다
    return Response.json({ error: "검색 서버에 연결할 수 없어요" }, { status: 503 });
  }
}
