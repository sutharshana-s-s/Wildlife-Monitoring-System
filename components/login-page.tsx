"use client"

import { useState } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import { Shield, TreePine, AlertTriangle, MapPin, Eye, EyeOff } from "lucide-react"
import { useToast } from "@/hooks/use-toast"

interface LoginFormData {
  email: string
  password: string // Keep for compatibility, but not used
}

interface RegisterFormData {
  email: string
  fullName: string
  role: string
}

export function LoginPage() {
  const [isLoading, setIsLoading] = useState(false)
  const [showRegister, setShowRegister] = useState(false)
  const [showPassword, setShowPassword] = useState(false)
  const [showConfirmPassword, setShowConfirmPassword] = useState(false)
  const { toast } = useToast()

  // Login form state
  const [loginForm, setLoginForm] = useState<LoginFormData>({
    email: "",
    password: ""
  })

  // Register form state
  const [registerForm, setRegisterForm] = useState<RegisterFormData>({
    email: "",
    fullName: "",
    role: "ranger"
  })

  const handleGoogleLogin = async () => {
    setIsLoading(true)
    try {
      // For now, simulate Google login
      toast({
        title: "Google Login",
        description: "Google OAuth integration coming soon. Please use email login.",
        variant: "default"
      })
      
      // TODO: Implement actual Google OAuth flow
      setTimeout(() => {
        setIsLoading(false)
      }, 2000)
    } catch (error) {
      setIsLoading(false)
      toast({
        title: "Login Failed",
        description: "Google login is not yet configured.",
        variant: "destructive"
      })
    }
  }

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault()
    setIsLoading(true)

    try {
      const response = await fetch('/api/auth/login', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          email: loginForm.email,
          role: 'ranger' // Default role for login
        }),
      })

      const data = await response.json()

      if (response.ok) {
        toast({
          title: "Login Successful",
          description: `Welcome ${data.user.full_name}!`,
          variant: "default"
        })
        
        // Redirect to dashboard
        window.location.href = "/dashboard"
      } else {
        throw new Error(data.error || 'Login failed')
      }
    } catch (error: any) {
      toast({
        title: "Login Failed",
        description: error.message || "Please check your email and try again.",
        variant: "destructive"
      })
    } finally {
      setIsLoading(false)
    }
  }

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault()

    setIsLoading(true)

    try {
      const response = await fetch('/api/auth/register', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          email: registerForm.email,
          full_name: registerForm.fullName,
          role: registerForm.role
        }),
      })

      const data = await response.json()

      if (response.ok) {
        toast({
          title: "Registration Successful",
          description: "Your account has been created. You can now login.",
          variant: "default"
        })
        
        // Switch to login form
        setShowRegister(false)
        setLoginForm({ email: registerForm.email, password: "" })
      } else {
        throw new Error(data.error || 'Registration failed')
      }
    } catch (error: any) {
      toast({
        title: "Registration Failed",
        description: error.message || "Please check your information and try again.",
        variant: "destructive"
      })
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-background via-muted to-background flex items-center justify-center p-4">
      <div className="w-full max-w-md space-y-8">
        {/* Header Section */}
        <div className="text-center space-y-4">
          <div className="flex justify-center items-center space-x-2 mb-6">
            <div className="p-3 bg-primary rounded-full">
              <Shield className="h-8 w-8 text-primary-foreground" />
            </div>
            <TreePine className="h-8 w-8 text-primary" />
            <AlertTriangle className="h-6 w-6 text-secondary" />
            <MapPin className="h-6 w-6 text-chart-4" />
          </div>
          <h1 className="text-3xl font-bold text-foreground text-balance">Wildlife Monitoring System</h1>
          <p className="text-muted-foreground text-pretty">Bandipur-Mysore Highway Area</p>
          <p className="text-sm text-muted-foreground text-pretty">Forest Department & Community Safety Platform</p>
        </div>

        {/* Login Card */}
        <Card className="border-border shadow-lg">
          <CardHeader className="space-y-2 text-center">
            <CardTitle className="text-xl text-card-foreground">
              {showRegister ? "Create Account" : "Secure Access Portal"}
            </CardTitle>
            <CardDescription className="text-muted-foreground">
              {showRegister 
                ? "Register as a forest ranger or community member"
                : "For authorized forest rangers and registered community members"
              }
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            {!showRegister ? (
              // Login Form
              <>
                {/* Google Authentication Button */}
                <Button
                  onClick={handleGoogleLogin}
                  disabled={isLoading}
                  className="w-full bg-primary hover:bg-primary/90 text-primary-foreground"
                  size="lg"
                >
                  {isLoading ? (
                    <div className="flex items-center space-x-2">
                      <div className="w-4 h-4 border-2 border-primary-foreground border-t-transparent rounded-full animate-spin" />
                      <span>Authenticating...</span>
                    </div>
                  ) : (
                    <div className="flex items-center space-x-2">
                      <svg className="w-5 h-5" viewBox="0 0 24 24">
                        <path
                          fill="currentColor"
                          d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"
                        />
                        <path
                          fill="currentColor"
                          d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"
                        />
                        <path
                          fill="currentColor"
                          d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"
                        />
                        <path
                          fill="currentColor"
                          d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"
                        />
                      </svg>
                      <span>Continue with Google</span>
                    </div>
                  )}
                </Button>

                {/* Alternative Login Form */}
                <div className="relative">
                  <div className="absolute inset-0 flex items-center">
                    <span className="w-full border-t border-border" />
                  </div>
                  <div className="relative flex justify-center text-xs uppercase">
                    <span className="bg-card px-2 text-muted-foreground">Or use credentials</span>
                  </div>
                </div>

                <form onSubmit={handleLogin} className="space-y-4">
                  <div className="space-y-2">
                    <Label htmlFor="email" className="text-card-foreground">
                      Email Address
                    </Label>
                    <Input
                      id="email"
                      type="email"
                      placeholder="your@email.com"
                      className="bg-input border-border"
                      value={loginForm.email}
                      onChange={(e) => setLoginForm(prev => ({ ...prev, email: e.target.value }))}
                      required
                    />
                  </div>
                  <div className="text-sm text-muted-foreground">
                    Note: This is a demo system. Simply enter your email to login. If you don't have an account, one will be created automatically.
                  </div>
                  <Button 
                    type="submit" 
                    className="w-full bg-primary hover:bg-primary/90 text-primary-foreground"
                    disabled={isLoading}
                  >
                    {isLoading ? (
                      <div className="flex items-center space-x-2">
                        <div className="w-4 h-4 border-2 border-primary-foreground border-t-transparent rounded-full animate-spin" />
                        <span>Signing In...</span>
                      </div>
                    ) : (
                      "Sign In"
                    )}
                  </Button>
                </form>

                {/* Register Link */}
                <div className="text-center">
                  <Button
                    type="button"
                    variant="link"
                    className="text-primary hover:text-primary/80"
                    onClick={() => setShowRegister(true)}
                  >
                    Don't have an account? Register here
                  </Button>
                </div>
              </>
            ) : (
              // Registration Form
              <form onSubmit={handleRegister} className="space-y-4">
                <div className="grid grid-cols-2 gap-4">
                  <div className="space-y-2">
                    <Label htmlFor="fullName" className="text-card-foreground">
                      Full Name *
                    </Label>
                    <Input
                      id="fullName"
                      type="text"
                      placeholder="John Doe"
                      className="bg-input border-border"
                      value={registerForm.fullName}
                      onChange={(e) => setRegisterForm(prev => ({ ...prev, fullName: e.target.value }))}
                      required
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="role" className="text-card-foreground">
                      Role *
                    </Label>
                    <Select value={registerForm.role} onValueChange={(value) => setRegisterForm(prev => ({ ...prev, role: value }))}>
                      <SelectTrigger className="bg-input border-border">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        <SelectItem value="viewer">Viewer</SelectItem>
                        <SelectItem value="ranger">Forest Ranger</SelectItem>
                        <SelectItem value="researcher">Researcher</SelectItem>
                        <SelectItem value="admin">Admin</SelectItem>
                      </SelectContent>
                    </Select>
                  </div>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="email" className="text-card-foreground">
                    Email Address *
                  </Label>
                  <Input
                    id="email"
                    type="email"
                    placeholder="your@email.com"
                    className="bg-input border-border"
                    value={registerForm.email}
                    onChange={(e) => setRegisterForm(prev => ({ ...prev, email: e.target.value }))}
                    required
                  />
                </div>

                <div className="text-sm text-muted-foreground">
                  Note: This is a simplified demo system. No password is required for registration.
                </div>

                <Button 
                  type="submit" 
                  className="w-full bg-primary hover:bg-primary/90 text-primary-foreground"
                  disabled={isLoading}
                >
                  {isLoading ? (
                    <div className="flex items-center space-x-2">
                      <div className="w-4 h-4 border-2 border-primary-foreground border-t-transparent rounded-full animate-spin" />
                      <span>Creating Account...</span>
                    </div>
                  ) : (
                    "Create Account"
                  )}
                </Button>

                {/* Login Link */}
                <div className="text-center">
                  <Button
                    type="button"
                    variant="link"
                    className="text-primary hover:text-primary/80"
                    onClick={() => setShowRegister(false)}
                  >
                    Already have an account? Sign in here
                  </Button>
                </div>
              </form>
            )}

            {/* Emergency Contact */}
            <div className="pt-4 border-t border-border">
              <div className="text-center space-y-2">
                <p className="text-xs text-muted-foreground">Emergency Wildlife Conflict Hotline</p>
                <p className="text-sm font-semibold text-secondary">📞 1800-XXX-WILD (9453)</p>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Footer */}
        <div className="text-center text-xs text-muted-foreground space-y-1">
          <p>Karnataka Forest Department</p>
          <p>Bandipur Tiger Reserve & Wildlife Sanctuary</p>
        </div>
      </div>
    </div>
  )
}
