import { NextRequest, NextResponse } from 'next/server'

const API_BASE_URL = process.env.FLASK_API_URL || 'http://localhost:5000'

export async function GET(request: NextRequest) {
  try {
    // Get the auth token from cookies
    const token = request.cookies.get('auth_token')?.value

    if (!token) {
      return NextResponse.json(
        { error: 'No authentication token found' },
        { status: 401 }
      )
    }

    // Get query parameters from the request URL
    const { searchParams } = new URL(request.url)
    const status = searchParams.get('status') || 'all'
    const limit = searchParams.get('limit') || '20'
    const offset = searchParams.get('offset') || '0'

    // Build query string
    const queryParams = new URLSearchParams({
      status,
      limit,
      offset
    })

    const response = await fetch(`${API_BASE_URL}/alerts?${queryParams}`, {
      method: 'GET',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json',
      },
    })

    const data = await response.json()
    
    if (!response.ok) {
      // If token is invalid, clear the cookie
      if (response.status === 401) {
        const responseObj = NextResponse.json(data, { status: response.status })
        responseObj.cookies.delete('auth_token')
        return responseObj
      }
    }

    return NextResponse.json(data, { status: response.status })
  } catch (error) {
    console.error('Alerts API error:', error)
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    )
  }
}