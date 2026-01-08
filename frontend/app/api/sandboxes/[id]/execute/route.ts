import { NextRequest, NextResponse } from "next/server"

const SANDBOX_API_URL = process.env.SANDBOX_API_URL || "http://localhost:8000"

export async function POST(
  request: NextRequest,
  { params }: { params: Promise<{ id: string }> }
) {
  const { id } = await params
  const apiKey = request.headers.get("X-API-Key")
  
  try {
    const body = await request.json()
    
    const response = await fetch(`${SANDBOX_API_URL}/sandboxes/${id}/execute`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        ...(apiKey ? { "X-API-Key": apiKey } : {}),
      },
      body: JSON.stringify(body),
    })
    
    if (!response.ok) {
      const error = await response.json()
      return NextResponse.json(error, { status: response.status })
    }
    
    const data = await response.json()
    return NextResponse.json(data)
  } catch (error) {
    console.error("Sandbox API error:", error)
    return NextResponse.json(
      { error: "Failed to connect to sandbox service" },
      { status: 503 }
    )
  }
}
