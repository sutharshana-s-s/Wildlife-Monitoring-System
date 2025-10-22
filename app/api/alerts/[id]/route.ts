import { NextRequest, NextResponse } from 'next/server'

const API_BASE_URL = process.env.FLASK_API_URL || 'http://localhost:5000'

export async function PUT(
  request: NextRequest,
  { params }: { params: { id: string } }
) {
  try {
    // Get the auth token from cookies
    const token = request.cookies.get('auth_token')?.value

    if (!token) {
      return NextResponse.json(
        { error: 'No authentication token found' },
        { status: 401 }
      )
    }

    const body = await request.json()
    const alertId = params.id

    const response = await fetch(`${API_BASE_URL}/alerts/${alertId}`, {
      method: 'PUT',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(body),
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
    console.error('Update alert API error:', error)
    return NextResponse.json(
      { error: 'Internal server error' },
      { status: 500 }
    )
  }
}