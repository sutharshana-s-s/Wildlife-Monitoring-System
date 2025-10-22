import { NextResponse } from 'next/server'
import type { NextRequest } from 'next/server'

// Add paths that require authentication
const protectedPaths = ['/dashboard']

// Add paths that should redirect to dashboard if user is already logged in
const guestOnlyPaths = ['/']

export function middleware(request: NextRequest) {
  const token = request.cookies.get('auth_token')?.value
  const { pathname } = request.nextUrl

  // Check if the current path requires authentication
  const isProtectedPath = protectedPaths.some(path => pathname.startsWith(path))
  
  // Check if the current path is guest-only (login page)
  const isGuestOnlyPath = guestOnlyPaths.includes(pathname)

  // If accessing a protected path without a token, redirect to login
  if (isProtectedPath && !token) {
    return NextResponse.redirect(new URL('/', request.url))
  }

  // If accessing login page while logged in, redirect to dashboard
  if (isGuestOnlyPath && token) {
    return NextResponse.redirect(new URL('/dashboard', request.url))
  }

  return NextResponse.next()
}

export const config = {
  matcher: [
    '/((?!api|_next/static|_next/image|favicon.ico).*)',
  ],
}
