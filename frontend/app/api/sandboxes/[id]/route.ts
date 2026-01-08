import { NextRequest, NextResponse } from "next/server"

const SANDBOX_API_URL = process.env.SANDBOX_API_URL || "http://localhost:8000"

export async function GET(
  request: NextRequest,
  { params }: { params: Promise<{ id: string }> }
) {
  const { id } = await params
  
  try {
    const response = await fetch(`${SANDBOX_API_URL}/sandboxes/${id}`)
    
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

export async function DELETE(
  request: NextRequest,
  { params }: { params: Promise<{ id: string }> }
) {
  const { id } = await params
  
  try {
    const response = await fetch(`${SANDBOX_API_URL}/sandboxes/${id}`, {
      method: "DELETE",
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
