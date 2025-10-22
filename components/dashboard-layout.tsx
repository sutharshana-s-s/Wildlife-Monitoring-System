"use client"

import type React from "react"

import { useState, useEffect, useRef } from "react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Input } from "@/components/ui/input"
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select"
import {
  Shield,
  MapPin,
  Search,
  Radio,
  Map,
  Bell,
  User,
  LogOut,
  Menu,
  X,
  Play,
  Pause,
  Volume2,
  AlertTriangle,
  CheckCircle,
  Clock,
  Target,
  Zap,
  Wifi,
  WifiOff,
  Activity,
  Satellite,
  Upload,
} from "lucide-react"
import { useToast } from "@/hooks/use-toast"

interface User {
  id: number
  email: string
  full_name: string
  role: string
  department?: string
  phone?: string
}

interface DashboardLayoutProps {
  userRole?: string
}

const getRiskLevelColor = (level: string) => {
  switch (level) {
    case "Critical":
      return "bg-destructive text-destructive-foreground"
    case "High":
      return "bg-secondary text-secondary-foreground"
    case "Medium":
      return "bg-chart-2 text-white"
    case "Low":
      return "bg-chart-4 text-white"
    default:
      return "bg-muted text-muted-foreground"
  }
}

const getStatusColor = (status: string) => {
  switch (status) {
    case "Active":
      return "bg-destructive text-destructive-foreground"
    case "Resolved":
      return "bg-chart-4 text-white"
    case "Investigating":
      return "bg-chart-2 text-white"
    default:
      return "bg-muted text-muted-foreground"
  }
}

export function DashboardLayout({ userRole: initialUserRole }: DashboardLayoutProps) {
  const [activeTab, setActiveTab] = useState("search")
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [isOnline, setIsOnline] = useState(true)
  const [lastUpdate, setLastUpdate] = useState(new Date())
  const [user, setUser] = useState<User | null>(null)
  const [userRole, setUserRole] = useState(initialUserRole || "community")
  const { toast } = useToast()

  // Fetch current user info
  useEffect(() => {
    const fetchUser = async () => {
      try {
        const response = await fetch('/api/auth/me')
        if (response.ok) {
          const data = await response.json()
          setUser(data.user)
          setUserRole(data.user.role)
          console.log('[DEBUG] User authenticated:', data.user.email)
        } else if (response.status === 401) {
          // Token is invalid, redirect to login
          console.log('[DEBUG] User not authenticated, redirecting to login')
          window.location.href = "/"
        }
      } catch (error) {
        console.error('Failed to fetch user info:', error)
      }
    }

    fetchUser()
  }, [])

  const handleLogout = async () => {
    try {
      const response = await fetch('/api/auth/logout', {
        method: 'POST',
      })

      if (response.ok) {
        toast({
          title: "Logged Out",
          description: "You have been successfully logged out.",
          variant: "default"
        })
        window.location.href = "/"
      } else {
        throw new Error('Logout failed')
      }
    } catch (error) {
      toast({
        title: "Logout Failed",
        description: "Failed to logout. Please try again.",
        variant: "destructive"
      })
    }
  }

  useEffect(() => {
    const interval = setInterval(() => {
      setLastUpdate(new Date())
      // Simulate occasional connection issues
      if (Math.random() < 0.05) {
        setIsOnline(false)
        setTimeout(() => setIsOnline(true), 2000)
      }
    }, 5000)

    return () => clearInterval(interval)
  }, [])

  const menuItems = [
    // { id: "analytics", label: "Real-Time Analytics", icon: Activity },
    { id: "search", label: "Animal Search & Audio", icon: Search },
    // { id: "audio-classify", label: "Audio Classification", icon: Volume2 },
    { id: "detection", label: "Real-Time Detection", icon: Radio },
    // { id: "proximity", label: "Live Bandipur Map", icon: Map },
    { id: "alerts", label: "Alert Management", icon: Bell },
  ]

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="bg-card border-b border-border shadow-sm">
        <div className="flex items-center justify-between px-4 py-3">
          <div className="flex items-center space-x-4">
            <Button variant="ghost" size="sm" onClick={() => setSidebarOpen(!sidebarOpen)} className="lg:hidden">
              {sidebarOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
            </Button>
            <div className="flex items-center space-x-2">
              <Shield className="h-8 w-8 text-primary" />
              <div>
                <h1 className="text-xl font-bold text-foreground">Bandipur Wildlife Monitor</h1>
                <p className="text-xs text-muted-foreground">Government of Karnataka • Forest Department</p>
              </div>
            </div>
          </div>

          <div className="flex items-center space-x-4">
            <div className="flex items-center space-x-2">
              {isOnline ? <Wifi className="h-4 w-4 text-chart-4" /> : <WifiOff className="h-4 w-4 text-destructive" />}
              <span className="text-sm text-muted-foreground">{isOnline ? "Connected" : "Reconnecting..."}</span>
            </div>
            <div className="text-sm text-muted-foreground">Last update: {lastUpdate.toLocaleTimeString()}</div>
            
            {/* User Info */}
            {user && (
              <div className="flex items-center space-x-2">
                <div className="text-right">
                  <div className="text-sm font-medium">{user.full_name}</div>
                  <div className="text-xs text-muted-foreground">{user.email}</div>
                </div>
                <Badge variant="outline" className="capitalize">{user.role}</Badge>
              </div>
            )}
            
            <Button variant="ghost" size="sm" title="User Profile">
              <User className="h-4 w-4" />
            </Button>
            <Button 
              variant="ghost" 
              size="sm" 
              onClick={handleLogout}
              title="Logout"
            >
              <LogOut className="h-4 w-4" />
            </Button>
          </div>
        </div>
      </header>

      <div className="flex">
        {/* Sidebar */}
        <aside
          className={`${sidebarOpen ? "w-64" : "w-0"} transition-all duration-300 overflow-hidden bg-card border-r border-border`}
        >
          <nav className="p-4 space-y-2">
            {menuItems.map((item) => (
              <Button
                key={item.id}
                variant={activeTab === item.id ? "default" : "ghost"}
                className="w-full justify-start"
                onClick={() => setActiveTab(item.id)}
              >
                <item.icon className="h-4 w-4 mr-2" />
                {item.label}
              </Button>
            ))}
          </nav>
        </aside>

        {/* Main Content */}
        <main className="flex-1 p-6">
          {activeTab === "analytics" && <RealTimeAnalyticsTab />}
          {activeTab === "search" && <AnimalSearchTab />}
          {activeTab === "audio-classify" && <AudioClassificationTab />}
          {activeTab === "detection" && <RealTimeDetectionTab isOnline={isOnline} />}
          {activeTab === "proximity" && <LiveBandipurMapTab />}
          {activeTab === "alerts" && <AlertManagementTab />}
        </main>
      </div>
    </div>
  )
}

function RealTimeAnalyticsTab() {
  const [timeRange, setTimeRange] = useState("24h")
  const [liveStats, setLiveStats] = useState({
    totalDetections: 47,
    activeAlerts: 3,
    resolvedIncidents: 12,
    avgResponseTime: 4.2,
    criticalZones: 2,
    trafficFlow: 156,
    sensorStatus: 94,
    weatherCondition: "Clear",
  })

  const [detectionTrends, setDetectionTrends] = useState([
    { time: "00:00", tigers: 2, elephants: 8, leopards: 1, bears: 0, total: 11 },
    { time: "04:00", tigers: 1, elephants: 12, leopards: 2, bears: 1, total: 16 },
    { time: "08:00", tigers: 0, elephants: 6, leopards: 1, bears: 0, total: 7 },
    { time: "12:00", tigers: 1, elephants: 3, leopards: 0, bears: 0, total: 4 },
    { time: "16:00", tigers: 2, elephants: 9, leopards: 3, bears: 1, total: 15 },
    { time: "20:00", tigers: 3, elephants: 14, leopards: 2, bears: 2, total: 21 },
  ])

  const [conflictPredictions, setConflictPredictions] = useState([
    { zone: "KM 8-12 Elephant Corridor", risk: 85, trend: "increasing", nextIncident: "2-4 hours" },
    { zone: "KM 15-18 Tiger Territory", risk: 72, trend: "stable", nextIncident: "6-8 hours" },
    { zone: "KM 22-25 Leopard Range", risk: 45, trend: "decreasing", nextIncident: "12+ hours" },
  ])

  useEffect(() => {
    const interval = setInterval(() => {
      setLiveStats((prev) => ({
        ...prev,
        totalDetections: prev.totalDetections + Math.floor(Math.random() * 3),
        trafficFlow: Math.max(50, prev.trafficFlow + (Math.random() - 0.5) * 20),
        sensorStatus: Math.max(85, Math.min(100, prev.sensorStatus + (Math.random() - 0.5) * 5)),
      }))
    }, 10000)

    return () => clearInterval(interval)
  }, [])

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-foreground mb-2">Real-Time Wildlife Analytics Dashboard</h2>
        <p className="text-muted-foreground">Live monitoring, predictive analysis, and conflict prevention insights</p>
      </div>

      {/* Live Statistics Grid */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card className="bg-gradient-to-br from-primary/10 to-primary/5">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <div className="text-2xl font-bold text-primary">{liveStats.totalDetections}</div>
                <div className="text-sm text-muted-foreground">Total Detections (24h)</div>
              </div>
              <Activity className="h-8 w-8 text-primary/60" />
            </div>
            <div className="text-xs text-chart-4 mt-2">↗ +12% from yesterday</div>
          </CardContent>
        </Card>

        <Card className="bg-gradient-to-br from-destructive/10 to-destructive/5">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <div className="text-2xl font-bold text-destructive">{liveStats.activeAlerts}</div>
                <div className="text-sm text-muted-foreground">Active Alerts</div>
              </div>
              <AlertTriangle className="h-8 w-8 text-destructive/60" />
            </div>
            <div className="text-xs text-destructive mt-2">2 Critical, 1 High</div>
          </CardContent>
        </Card>

        <Card className="bg-gradient-to-br from-chart-4/10 to-chart-4/5">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <div className="text-2xl font-bold text-chart-4">{liveStats.avgResponseTime} min</div>
                <div className="text-sm text-muted-foreground">Avg Response Time</div>
              </div>
              <Clock className="h-8 w-8 text-chart-4/60" />
            </div>
            <div className="text-xs text-chart-4 mt-2">↘ -0.8 min improvement</div>
          </CardContent>
        </Card>

        <Card className="bg-gradient-to-br from-secondary/10 to-secondary/5">
          <CardContent className="p-4">
            <div className="flex items-center justify-between">
              <div>
                <div className="text-2xl font-bold text-secondary">{liveStats.sensorStatus}%</div>
                <div className="text-sm text-muted-foreground">Sensor Network</div>
              </div>
              <Satellite className="h-8 w-8 text-secondary/60" />
            </div>
            <div className="text-xs text-chart-4 mt-2">47/50 sensors online</div>
          </CardContent>
        </Card>
      </div>

      {/* Detection Trends Chart */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center justify-between">
            <span>Wildlife Detection Trends</span>
            <Select value={timeRange} onValueChange={setTimeRange}>
              <SelectTrigger className="w-32">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="6h">Last 6 Hours</SelectItem>
                <SelectItem value="24h">Last 24 Hours</SelectItem>
                <SelectItem value="7d">Last 7 Days</SelectItem>
              </SelectContent>
            </Select>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="h-64 w-full">
            <div className="grid grid-cols-6 gap-4 h-full">
              {detectionTrends.map((data, index) => (
                <div key={index} className="flex flex-col items-center">
                  <div className="text-xs text-muted-foreground mb-2">{data.time}</div>
                  <div className="flex-1 flex flex-col justify-end space-y-1 w-full">
                    <div
                      className="bg-destructive rounded-sm"
                      style={{ height: `${(data.tigers / 20) * 100}%`, minHeight: data.tigers > 0 ? "4px" : "0" }}
                      title={`Tigers: ${data.tigers}`}
                    />
                    <div
                      className="bg-secondary rounded-sm"
                      style={{ height: `${(data.elephants / 20) * 100}%`, minHeight: data.elephants > 0 ? "4px" : "0" }}
                      title={`Elephants: ${data.elephants}`}
                    />
                    <div
                      className="bg-chart-2 rounded-sm"
                      style={{ height: `${(data.leopards / 20) * 100}%`, minHeight: data.leopards > 0 ? "4px" : "0" }}
                      title={`Leopards: ${data.leopards}`}
                    />
                    <div
                      className="bg-chart-4 rounded-sm"
                      style={{ height: `${(data.bears / 20) * 100}%`, minHeight: data.bears > 0 ? "4px" : "0" }}
                      title={`Bears: ${data.bears}`}
                    />
                  </div>
                  <div className="text-xs font-medium mt-2">{data.total}</div>
                </div>
              ))}
            </div>
            <div className="flex justify-center space-x-4 mt-4 text-xs">
              <div className="flex items-center space-x-1">
                <div className="w-3 h-3 bg-destructive rounded-sm" />
                <span>Tigers</span>
              </div>
              <div className="flex items-center space-x-1">
                <div className="w-3 h-3 bg-secondary rounded-sm" />
                <span>Elephants</span>
              </div>
              <div className="flex items-center space-x-1">
                <div className="w-3 h-3 bg-chart-2 rounded-sm" />
                <span>Leopards</span>
              </div>
              <div className="flex items-center space-x-1">
                <div className="w-3 h-3 bg-chart-4 rounded-sm" />
                <span>Bears</span>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Conflict Prediction & Risk Assessment */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Target className="h-5 w-5" />
              <span>AI Conflict Predictions</span>
            </CardTitle>
            <CardDescription>Machine learning-based risk assessment for next 24 hours</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              {conflictPredictions.map((prediction, index) => (
                <div key={index} className="p-4 border border-border rounded-lg">
                  <div className="flex items-center justify-between mb-2">
                    <div className="font-medium">{prediction.zone}</div>
                    <Badge
                      className={
                        prediction.risk > 70
                          ? "bg-destructive text-destructive-foreground"
                          : prediction.risk > 50
                            ? "bg-secondary text-secondary-foreground"
                            : "bg-chart-4 text-white"
                      }
                    >
                      {prediction.risk}% Risk
                    </Badge>
                  </div>
                  <div className="space-y-2">
                    <div className="flex justify-between text-sm">
                      <span>Trend:</span>
                      <span
                        className={
                          prediction.trend === "increasing"
                            ? "text-destructive"
                            : prediction.trend === "stable"
                              ? "text-secondary"
                              : "text-chart-4"
                        }
                      >
                        {prediction.trend}
                      </span>
                    </div>
                    <div className="flex justify-between text-sm">
                      <span>Next Incident:</span>
                      <span className="text-muted-foreground">{prediction.nextIncident}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Zap className="h-5 w-5" />
              <span>System Performance</span>
            </CardTitle>
            <CardDescription>Real-time monitoring infrastructure status</CardDescription>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span>Audio Sensors</span>
                  <span className="text-chart-4">47/50 Online</span>
                </div>
                <div className="w-full bg-muted rounded-full h-2">
                  <div className="bg-chart-4 h-2 rounded-full" style={{ width: "94%" }} />
                </div>
              </div>

              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span>GPS Collars</span>
                  <span className="text-chart-4">23/28 Active</span>
                </div>
                <div className="w-full bg-muted rounded-full h-2">
                  <div className="bg-chart-4 h-2 rounded-full" style={{ width: "82%" }} />
                </div>
              </div>

              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span>Camera Traps</span>
                  <span className="text-secondary">31/35 Functional</span>
                </div>
                <div className="w-full bg-muted rounded-full h-2">
                  <div className="bg-secondary h-2 rounded-full" style={{ width: "89%" }} />
                </div>
              </div>

              <div className="space-y-2">
                <div className="flex justify-between text-sm">
                  <span>Communication Network</span>
                  <span className="text-chart-4">98% Uptime</span>
                </div>
                <div className="w-full bg-muted rounded-full h-2">
                  <div className="bg-chart-4 h-2 rounded-full" style={{ width: "98%" }} />
                </div>
              </div>

              <div className="mt-4 p-3 bg-muted/50 rounded-lg">
                <div className="text-sm font-medium">Current Weather Impact</div>
                <div className="text-xs text-muted-foreground mt-1">
                  Clear conditions • Optimal sensor performance • No weather-related alerts
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <MapPin className="h-5 w-5" />
              <span>Audio Source Distance Map</span>
            </CardTitle>
            <CardDescription>Wildlife detection locations mapped by confidence scores and estimated distances</CardDescription>
          </CardHeader>
          <CardContent>
            <AudioDistanceMap />
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

function AudioClassificationTab() {
  const [uploadedFiles, setUploadedFiles] = useState<File[]>([])
  const [classificationResults, setClassificationResults] = useState<any[]>([])
  const [isProcessing, setIsProcessing] = useState(false)
  const [selectedFile, setSelectedFile] = useState<string | null>(null)
  const [dragActive, setDragActive] = useState(false)
  const [realTimeData, setRealTimeData] = useState<any[]>([])

  useEffect(() => {
    const interval = setInterval(() => {
      const newData = {
        id: `realtime-${Date.now()}`,
        timestamp: new Date(),
        species: ["Bengal Tiger", "Asian Elephant", "Indian Leopard", "Sloth Bear"][Math.floor(Math.random() * 4)],
        location: `Highway KM ${(Math.random() * 25 + 5).toFixed(1)}`,
        confidence: 85 + Math.random() * 15,
        status: "Live Detection",
      }
      setRealTimeData((prev) => [newData, ...prev.slice(0, 9)])
    }, 5000)

    return () => clearInterval(interval)
  }, [])

  const [audioDatabase, setAudioDatabase] = useState([
    {
      id: "audio-001",
      filename: "tiger_roar_bandipur_15km.wav",
      uploadedAt: new Date(Date.now() - 1000 * 60 * 30),
      classification: {
        species: "Bengal Tiger",
        confidence: 94.2,
        behavior: "Territorial Aggression",
        emotion: "Aggressive",
        location: "Highway KM 12.5",
        audioFeatures: {
          frequency: "85-1200 Hz",
          duration: "3.2s",
          decibel: "105 dB",
          spectralCentroid: 450.2,
          mfcc: [-2.1, 1.8, -0.9, 3.2, -1.5],
        },
      },
      status: "Processed",
    },
    {
      id: "audio-002",
      filename: "elephant_trumpet_km8.wav",
      uploadedAt: new Date(Date.now() - 1000 * 60 * 45),
      classification: {
        species: "Asian Elephant",
        confidence: 96.8,
        behavior: "Distress Call",
        emotion: "Distressed",
        location: "Highway KM 8.7",
        audioFeatures: {
          frequency: "300-2000 Hz",
          duration: "4.1s",
          decibel: "117 dB",
          spectralCentroid: 892.3,
          mfcc: [15.2, -12.1, 8.4, -5.2, 3.1],
        },
      },
      status: "Processed",
    },
  ])

  const handleFileUpload = (files: FileList | File[]) => {
    const fileArray = Array.from(files)
    setUploadedFiles((prev) => [...prev, ...fileArray])
    setIsProcessing(true)

    // Simulate Firebase upload and ML processing
    fileArray.forEach((file) => {
      setTimeout(
        () => {
          const mockClassification = {
            id: `audio-${Date.now()}-${Math.random()}`,
            filename: file.name,
            uploadedAt: new Date(),
            classification: {
              species: ["Bengal Tiger", "Asian Elephant", "Indian Leopard", "Sloth Bear"][
                Math.floor(Math.random() * 4)
              ],
              confidence: 85 + Math.random() * 15,
              behavior: ["Territorial", "Distress", "Mating Call", "Warning"][Math.floor(Math.random() * 4)],
              emotion: ["Aggressive", "Distressed", "Alert", "Calm"][Math.floor(Math.random() * 4)],
              location: `Highway KM ${(Math.random() * 25 + 5).toFixed(1)}`,
              audioFeatures: {
                frequency: `${Math.floor(Math.random() * 500 + 50)}-${Math.floor(Math.random() * 2000 + 1000)} Hz`,
                duration: `${(Math.random() * 4 + 1).toFixed(1)}s`,
                decibel: `${Math.floor(Math.random() * 40 + 80)} dB`,
                spectralCentroid: Math.random() * 1000 + 200,
                mfcc: Array.from({ length: 5 }, () => (Math.random() - 0.5) * 20),
              },
            },
            status: "Processed",
          }
          setAudioDatabase((prev) => [mockClassification, ...prev])
          setIsProcessing(false)
        },
        3000 + Math.random() * 2000,
      )
    })
  }

  const handleDrag = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true)
    } else if (e.type === "dragleave") {
      setDragActive(false)
    }
  }

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFileUpload(e.dataTransfer.files)
    }
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold text-green-800 mb-2">🎵 Wildlife Audio Classification System</h2>
        <p className="text-green-600">
          Upload wildlife audio recordings for real-time species identification and behavioral analysis
        </p>
      </div>

      {/* Real-time Data Stream */}
      <Card className="border-green-200 bg-green-50">
        <CardHeader>
          <CardTitle className="flex items-center space-x-2 text-green-800">
            <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse"></div>
            <span>Live Firebase Data Stream</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-2 max-h-40 overflow-y-auto">
            {realTimeData.map((data) => (
              <div
                key={data.id}
                className="flex items-center justify-between p-2 bg-white rounded border border-green-200"
              >
                <div className="flex items-center space-x-3">
                  <Badge variant="outline" className="bg-green-100 text-green-800">
                    {data.species}
                  </Badge>
                  <span className="text-sm">{data.location}</span>
                </div>
                <div className="text-xs text-green-600">
                  {data.confidence.toFixed(1)}% • {data.timestamp.toLocaleTimeString()}
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>

      {/* Enhanced Upload Interface */}
      <Card className="border-green-200">
        <CardHeader>
          <CardTitle className="flex items-center space-x-2 text-green-800">
            <Volume2 className="h-5 w-5" />
            <span>Audio Upload & Processing</span>
          </CardTitle>
          <CardDescription className="text-green-600">
            Supported formats: WAV, MP3, FLAC • Max file size: 50MB • Batch upload available
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            <div
              className={`border-2 border-dashed rounded-lg p-8 text-center transition-colors ${
                dragActive
                  ? "border-green-500 bg-green-50"
                  : "border-green-300 hover:border-green-400 hover:bg-green-25"
              }`}
              onDragEnter={handleDrag}
              onDragLeave={handleDrag}
              onDragOver={handleDrag}
              onDrop={handleDrop}
            >
              <input
                type="file"
                multiple
                accept="audio/*"
                onChange={(e) => e.target.files && handleFileUpload(e.target.files)}
                className="hidden"
                id="audio-upload"
              />
              <label htmlFor="audio-upload" className="cursor-pointer">
                <Volume2 className="h-12 w-12 mx-auto mb-4 text-green-600" />
                <div className="text-lg font-medium mb-2 text-green-800">Choose Audio Files or Drag & Drop</div>
                <div className="text-sm text-green-600">Upload wildlife audio recordings for AI classification</div>
                <Button className="mt-4 bg-green-600 hover:bg-green-700">
                  <Upload className="h-4 w-4 mr-2" />
                  Browse Files
                </Button>
              </label>
            </div>

            {isProcessing && (
              <div className="flex items-center justify-center p-4 bg-green-50 rounded-lg border border-green-200">
                <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-green-600 mr-3"></div>
                <span className="text-green-800">Processing audio with Firebase ML...</span>
              </div>
            )}

            {uploadedFiles.length > 0 && (
              <div className="space-y-2">
                <h4 className="font-medium text-green-800">Recently Uploaded ({uploadedFiles.length} files)</h4>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
                  {uploadedFiles.map((file, index) => (
                    <div
                      key={index}
                      className="flex items-center justify-between p-3 border border-green-200 rounded-lg bg-green-50"
                    >
                      <div className="flex items-center space-x-3">
                        <Volume2 className="h-4 w-4 text-green-600" />
                        <div>
                          <div className="text-sm font-medium text-green-800">{file.name}</div>
                          <div className="text-xs text-green-600">{(file.size / 1024 / 1024).toFixed(2)} MB</div>
                        </div>
                      </div>
                      <Badge variant="outline" className="bg-yellow-100 text-yellow-800">
                        {isProcessing ? "Processing..." : "Completed"}
                      </Badge>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Classification Results */}
      <Card className="border-green-200">
        <CardHeader>
          <CardTitle className="text-green-800">Classification Results Database</CardTitle>
          <CardDescription className="text-green-600">
            AI-powered species identification with behavioral analysis
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {audioDatabase.map((audio) => (
              <div key={audio.id} className="border border-green-200 rounded-lg p-4 bg-green-50">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center space-x-3">
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => setSelectedFile(selectedFile === audio.id ? null : audio.id)}
                      className="border-green-300 text-green-700 hover:bg-green-100"
                    >
                      <Play className="h-4 w-4 mr-1" />
                      Play
                    </Button>
                    <div>
                      <div className="font-medium text-green-800">{audio.filename}</div>
                      <div className="text-xs text-green-600">Uploaded: {audio.uploadedAt.toLocaleString()}</div>
                    </div>
                  </div>
                  <Badge className="bg-green-600 text-white">{audio.status}</Badge>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="space-y-2">
                    <h4 className="font-medium text-green-800">Species Classification</h4>
                    <div className="space-y-1">
                      <div className="flex justify-between">
                        <span className="text-sm text-green-700">{audio.classification.species}</span>
                        <span className="text-sm font-medium text-green-800">
                          {audio.classification.confidence.toFixed(1)}%
                        </span>
                      </div>
                      <div className="w-full bg-green-200 rounded-full h-2">
                        <div
                          className="bg-green-600 h-2 rounded-full"
                          style={{ width: `${audio.classification.confidence}%` }}
                        ></div>
                      </div>
                    </div>
                  </div>

                  <div className="space-y-2">
                    <h4 className="font-medium text-green-800">Behavioral Analysis</h4>
                    <div className="space-y-1">
                      <Badge variant="outline" className="bg-green-100 text-green-800">
                        {audio.classification.behavior}
                      </Badge>
                      <Badge variant="outline" className="bg-green-100 text-green-800">
                        {audio.classification.emotion}
                      </Badge>
                    </div>
                  </div>

                  <div className="space-y-2">
                    <h4 className="font-medium text-green-800">Location & Features</h4>
                    <div className="text-sm text-green-700">
                      <div>📍 {audio.classification.location}</div>
                      <div>🔊 {audio.classification.audioFeatures.frequency}</div>
                      <div>⏱️ {audio.classification.audioFeatures.duration}</div>
                    </div>
                  </div>
                </div>

                {selectedFile === audio.id && (
                  <div className="mt-4 p-3 bg-white rounded border border-green-200">
                    <h5 className="font-medium mb-2 text-green-800">Audio Playback & Analysis</h5>
                    <div className="flex items-center space-x-4 mb-3">
                      <div className="flex-1 bg-green-200 rounded-full h-2">
                        <div className="bg-green-600 h-2 rounded-full w-1/3"></div>
                      </div>
                      <span className="text-sm text-green-700">1.2s / 3.2s</span>
                    </div>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-2 text-xs text-green-700">
                      <div>Decibel: {audio.classification.audioFeatures.decibel}</div>
                      <div>Centroid: {audio.classification.audioFeatures.spectralCentroid.toFixed(1)} Hz</div>
                      <div>Duration: {audio.classification.audioFeatures.duration}</div>
                      <div>Quality: High</div>
                    </div>
                  </div>
                )}
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

function AnimalSearchTab() {
  const [selectedAnimal, setSelectedAnimal] = useState("")
  const [searchQuery, setSearchQuery] = useState("")
  const [playingAudio, setPlayingAudio] = useState<string | null>(null)
  const [audioAnalysis, setAudioAnalysis] = useState<any>(null)
  const [audioFiles, setAudioFiles] = useState<any[]>([])
  const [groupedAudioFiles, setGroupedAudioFiles] = useState<Record<string, any[]>>({})
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [totalFiles, setTotalFiles] = useState(0)
  const [totalSpecies, setTotalSpecies] = useState(0)
  const audioRef = useRef<HTMLAudioElement | null>(null)

  // Fetch audio files from API
  useEffect(() => {
    fetchAudioFiles()
  }, [])

  const fetchAudioFiles = async (species?: string) => {
    try {
      setLoading(true)
      setError(null)
      
      const params = new URLSearchParams()
      if (species) {
        params.append('species', species)
      }
      
      const response = await fetch(`/api/audio?${params.toString()}`)
      
      if (!response.ok) {
        throw new Error('Failed to fetch audio files')
      }
      
      const data = await response.json()
      
      setAudioFiles(data.audioFiles || [])
      setGroupedAudioFiles(data.groupedBySpecies || {})
      setTotalFiles(data.totalFiles || 0)
      setTotalSpecies(data.totalSpecies || 0)
      
      console.log('[AnimalSearch] Loaded', data.totalFiles, 'audio files from', data.totalSpecies, 'species')
      
    } catch (err) {
      console.error('[AnimalSearch] Error fetching audio files:', err)
      setError(err instanceof Error ? err.message : 'Failed to load audio files')
    } finally {
      setLoading(false)
    }
  }

  // Helper functions for audio analysis
  const generateWaveform = () => {
    return Array.from({ length: 50 }, () => Math.random() * 100)
  }

  const generateSpectralData = () => {
    return Array.from({ length: 20 }, () => Math.random() * 80 + 20)
  }

  const handlePlayAudio = async (audioFile: any) => {
    if (playingAudio === audioFile.id) {
      // Stop playing
      if (audioRef.current) {
        audioRef.current.pause()
        audioRef.current.currentTime = 0
      }
      setPlayingAudio(null)
      setAudioAnalysis(null)
    } else {
      // Start playing
      setPlayingAudio(audioFile.id)
      
      // Set audio analysis data
      setAudioAnalysis({
        frequency: audioFile.frequency,
        decibel: audioFile.decibel,
        waveform: generateWaveform(),
        spectralData: generateSpectralData(),
      })

      // For mock audio files, generate an audible test tone
      if (audioFile.url && audioFile.url.includes('/mock-audio/')) {
        try {
          // Create an AudioContext to generate a test tone
          const audioContext = new (window.AudioContext || (window as any).webkitAudioContext)()
          const oscillator = audioContext.createOscillator()
          const gainNode = audioContext.createGain()
          
          // Connect the nodes
          oscillator.connect(gainNode)
          gainNode.connect(audioContext.destination)
          
          // Set frequency based on the animal emotion
          const frequencies: { [key: string]: number } = {
            'Calm': 440,      // A4 note - soothing
            'Alert': 523,     // C5 note - higher pitch
            'Aggressive': 330, // E4 note - lower, more intense
            'Distressed': 294  // D4 note - lower, troubled
          }
          
          const baseFreq = frequencies[audioFile.emotion] || 440
          oscillator.frequency.setValueAtTime(baseFreq, audioContext.currentTime)
          oscillator.type = 'sine'
          
          // Set volume envelope
          gainNode.gain.setValueAtTime(0, audioContext.currentTime)
          gainNode.gain.linearRampToValueAtTime(0.3, audioContext.currentTime + 0.1) // Fade in
          gainNode.gain.linearRampToValueAtTime(0.3, audioContext.currentTime + 1.5) // Sustain
          gainNode.gain.linearRampToValueAtTime(0, audioContext.currentTime + 2) // Fade out
          
          // Add some frequency modulation for more natural sound
          const lfo = audioContext.createOscillator()
          const lfoGain = audioContext.createGain()
          lfo.connect(lfoGain)
          lfoGain.connect(oscillator.frequency)
          lfo.frequency.setValueAtTime(5, audioContext.currentTime) // 5Hz modulation
          lfoGain.gain.setValueAtTime(10, audioContext.currentTime) // ±10Hz variation
          
          // Start the oscillators
          oscillator.start(audioContext.currentTime)
          lfo.start(audioContext.currentTime)
          
          // Stop after 2 seconds
          oscillator.stop(audioContext.currentTime + 2)
          lfo.stop(audioContext.currentTime + 2)
          
          // Auto-stop the UI after audio ends
          setTimeout(() => {
            setPlayingAudio(null)
            setAudioAnalysis(null)
          }, 2100) // Slightly longer than audio duration
          
          console.log(`[AnimalSearch] Generated test tone for ${audioFile.species} (${audioFile.emotion}): ${baseFreq}Hz`)
          
        } catch (error) {
          console.error('[AnimalSearch] AudioContext error:', error)
          // Fallback to visual-only feedback
          setTimeout(() => {
            setPlayingAudio(null)
            setAudioAnalysis(null)
          }, 2000)
        }
      } else {
        // Try to play the actual audio file from Supabase
        try {
          if (audioRef.current) {
            audioRef.current.src = audioFile.url
            audioRef.current.volume = 0.7 // Set reasonable volume
            audioRef.current.play().catch((err) => {
              console.warn('[AnimalSearch] Audio playback failed:', err)
              // Show user feedback
              alert(`Audio file could not be played: ${audioFile.displayName}. This might be a mock file or the audio source is not available.`)
              // Simulate playback duration for mock files
              setTimeout(() => {
                setPlayingAudio(null)
                setAudioAnalysis(null)
              }, parseFloat(audioFile.duration.replace('s', '')) * 1000)
            })
          }
        } catch (err) {
          console.warn('[AnimalSearch] Audio setup failed:', err)
          // Fallback to visual feedback only
          setTimeout(() => {
            setPlayingAudio(null)
            setAudioAnalysis(null)
          }, 2000)
        }
      }
    }
  }

  const handleAudioEnd = () => {
    setPlayingAudio(null)
    setAudioAnalysis(null)
  }

  const handleSearch = async (query: string) => {
    setSearchQuery(query)
    if (query.trim()) {
      await fetchAudioFiles(query.trim())
    } else {
      await fetchAudioFiles()
    }
  }

  // Get unique species for display
  const availableSpecies = Object.keys(groupedAudioFiles).map(speciesName => ({
    id: speciesName.toLowerCase().replace(/\s+/g, '-'),
    name: speciesName,
    audioClips: groupedAudioFiles[speciesName],
    population: 'Data not available',
    habitat: 'Various habitats in Bandipur'
  }))

  // Filter species based on search
  const filteredSpecies = availableSpecies.filter(species =>
    species.name.toLowerCase().includes(searchQuery.toLowerCase())
  )

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-foreground mb-2">Wildlife Audio Library from Supabase</h2>
        <p className="text-muted-foreground">
          AI-powered wildlife audio analysis with real-time spectral data from cloud storage
        </p>
      </div>

      {/* Hidden audio element for playback */}
      <audio
        ref={audioRef}
        onEnded={handleAudioEnd}
        onError={(e) => {
          console.warn('[AnimalSearch] Audio error:', e)
          handleAudioEnd()
        }}
        style={{ display: 'none' }}
      />

      {/* Enhanced Search Interface */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Search className="h-5 w-5" />
              <span>Search Animals</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="space-y-2">
              <label className="text-sm font-medium">Text Search</label>
              <Input
                placeholder="Search by name or scientific name..."
                value={searchQuery}
                onChange={(e) => handleSearch(e.target.value)}
                className="bg-input"
              />
            </div>
            <div className="space-y-2">
              <label className="text-sm font-medium">Select Animal</label>
              <Select value={selectedAnimal} onValueChange={setSelectedAnimal}>
                <SelectTrigger className="bg-input">
                  <SelectValue placeholder="Choose an animal..." />
                </SelectTrigger>
                <SelectContent>
                  {filteredSpecies.map((animal) => (
                    <SelectItem key={animal.id} value={animal.id}>
                      {animal.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle>Audio Database Stats</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 gap-4 text-center">
              <div>
                <div className="text-2xl font-bold text-primary">{totalSpecies}</div>
                <div className="text-sm text-muted-foreground">Species Tracked</div>
              </div>
              <div>
                <div className="text-2xl font-bold text-chart-4">{totalFiles}</div>
                <div className="text-sm text-muted-foreground">Audio Samples</div>
              </div>
              <div>
                <div className="text-2xl font-bold text-chart-2">
                  {loading ? '...' : '98.7%'}
                </div>
                <div className="text-sm text-muted-foreground">AI Accuracy</div>
              </div>
              <div>
                <div className="text-2xl font-bold text-secondary">24/7</div>
                <div className="text-sm text-muted-foreground">Monitoring</div>
              </div>
            </div>
            {loading && (
              <div className="mt-4 flex items-center justify-center">
                <div className="animate-spin rounded-full h-6 w-6 border-b-2 border-primary"></div>
                <span className="ml-2 text-sm text-muted-foreground">Loading audio files...</span>
              </div>
            )}
            {error && (
              <div className="mt-4 p-3 bg-destructive/10 border border-destructive/20 rounded">
                <div className="text-sm text-destructive">{error}</div>
              </div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Activity className="h-5 w-5" />
              <span>Live Audio Analysis</span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            {audioAnalysis ? (
              <div className="space-y-3">
                <div className="text-sm">
                  <strong>Frequency:</strong> {audioAnalysis.frequency}
                </div>
                <div className="text-sm">
                  <strong>Volume:</strong> {audioAnalysis.decibel}
                </div>
                <div className="space-y-2">
                  <div className="text-xs text-muted-foreground">Waveform</div>
                  <div className="flex items-end space-x-1 h-12">
                    {audioAnalysis.waveform.slice(0, 20).map((value: number, i: number) => (
                      <div key={i} className="bg-primary rounded-t animate-pulse" style={{ height: `${value}%`, width: "4px" }} />
                    ))}
                  </div>
                </div>
                <div className="text-xs text-green-600 font-medium flex items-center space-x-1">
                  <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                  <span>🎵 Audio Generated Successfully</span>
                </div>
              </div>
            ) : (
              <div className="text-center text-muted-foreground py-4">
                <Volume2 className="h-8 w-8 mx-auto mb-2 opacity-50" />
                <div className="text-sm">Click "Play Audio" to hear wildlife sounds</div>
                <div className="text-xs mt-1">Test tones generated for demonstration</div>
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Enhanced Audio Clips Display */}
      {selectedAnimal &&
        (() => {
          const currentAnimal = filteredSpecies.find((animal) => animal.id === selectedAnimal)
          return (
            currentAnimal && (
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center space-x-2">
                    <Volume2 className="h-5 w-5" />
                    <span>{currentAnimal.name} - Audio Analysis</span>
                  </CardTitle>
                  <CardDescription>
                    <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-2">
                      <div>
                        <strong>Species:</strong> {currentAnimal.name}
                      </div>
                      <div>
                        <strong>Audio Clips:</strong> {currentAnimal.audioClips.length}
                      </div>
                      <div>
                        <strong>Source:</strong> Supabase Storage
                      </div>
                    </div>
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="grid gap-4">
                    {currentAnimal.audioClips.map((clip) => (
                      <div
                        key={clip.id}
                        className="flex items-center justify-between p-4 border border-border rounded-lg hover:bg-muted/50 transition-colors"
                      >
                        <div className="flex items-center space-x-4">
                          <Button
                            variant="outline"
                            size="sm"
                            onClick={() => handlePlayAudio(clip)}
                            className="flex items-center space-x-2"
                            disabled={loading}
                          >
                            {playingAudio === clip.id ? (
                              <>
                                <Pause className="h-4 w-4" />
                                <span>Playing</span>
                                <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
                              </>
                            ) : (
                              <>
                                <Play className="h-4 w-4" />
                                <span>Play Audio</span>
                              </>
                            )}
                          </Button>
                          <div>
                            <div className="font-medium">{clip.displayName || clip.name}</div>
                            <div className="text-sm text-muted-foreground">
                              {clip.duration} • {clip.frequency} • {clip.decibel}
                            </div>
                            <div className="text-xs text-muted-foreground">
                              � {clip.category}/{clip.subfolder} • �📍 {clip.location || 'Location not specified'}
                            </div>
                          </div>
                        </div>
                        <div className="flex items-center space-x-3">
                          <Badge className={`${getEmotionColor(clip.emotion)} flex items-center space-x-1`}>
                            {getEmotionIcon(clip.emotion)}
                            <span>{clip.emotion}</span>
                          </Badge>
                          <div className="text-right">
                            <div className="text-sm font-medium">{clip.confidence}%</div>
                            <div className="text-xs text-muted-foreground">Confidence</div>
                          </div>
                        </div>
                      </div>
                    ))}
                  </div>
                </CardContent>
              </Card>
            )
          )
        })()}

      {/* Animal List */}
      {!selectedAnimal && (
        <Card>
          <CardHeader>
            <CardTitle>Available Wildlife Species ({totalSpecies} total)</CardTitle>
            <CardDescription>
              {loading ? 'Loading species from Supabase...' : 'Click on any species to view their audio clips and behavioral analysis'}
            </CardDescription>
          </CardHeader>
          <CardContent>
            {loading ? (
              <div className="flex items-center justify-center py-8">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
                <span className="ml-3 text-muted-foreground">Loading audio files from Supabase...</span>
              </div>
            ) : error ? (
              <div className="text-center py-8">
                <div className="text-destructive mb-2">⚠️ Error Loading Audio Files</div>
                <div className="text-muted-foreground mb-4">{error}</div>
                <Button onClick={() => fetchAudioFiles()} variant="outline">
                  Retry
                </Button>
              </div>
            ) : filteredSpecies.length === 0 ? (
              <div className="text-center py-8 text-muted-foreground">
                <Volume2 className="h-12 w-12 mx-auto mb-4 opacity-50" />
                <div>No audio files found</div>
                <div className="text-sm mt-2">
                  {searchQuery ? `No results for "${searchQuery}"` : 'No audio files available in Supabase storage'}
                </div>
              </div>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {filteredSpecies.map((animal) => (
                  <div
                    key={animal.id}
                    className="p-4 border border-border rounded-lg hover:bg-muted/50 cursor-pointer transition-colors"
                    onClick={() => setSelectedAnimal(animal.id)}
                  >
                    <div className="font-medium">{animal.name}</div>
                    <div className="text-sm text-muted-foreground mt-1">
                      {animal.audioClips.length} audio samples available
                    </div>
                    <div className="text-xs text-muted-foreground mt-2">
                      📊 Latest: {animal.audioClips[0]?.timestamp ? 
                        new Date(animal.audioClips[0].timestamp).toLocaleDateString() : 
                        'No recent activity'
                      }
                    </div>
                  </div>
                ))}
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {/* Storage Info */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Radio className="h-5 w-5" />
            <span>Supabase Storage Information</span>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
            <div>
              <div className="font-medium text-foreground">Storage Bucket</div>
              <div className="text-muted-foreground">audios</div>
            </div>
            <div>
              <div className="font-medium text-foreground">Scan Mode</div>
              <div className="text-muted-foreground">All folders & subfolders</div>
            </div>
            <div>
              <div className="font-medium text-foreground">File Formats</div>
              <div className="text-muted-foreground">WAV, MP3, OGG, FLAC, M4A</div>
            </div>
          </div>
          {!loading && audioFiles.length > 0 && (
            <div className="mt-4 p-3 bg-muted/50 rounded-lg">
              <div className="text-sm font-medium mb-2">Folder Structure Sample</div>
              <div className="space-y-1">
                {audioFiles.slice(0, 3).map((file) => (
                  <div key={file.id} className="text-xs text-muted-foreground">
                    📁 {file.category}/{file.subfolder} → {file.species} → {file.displayName}
                  </div>
                ))}
                {audioFiles.length > 3 && (
                  <div className="text-xs text-muted-foreground">
                    📂 + {audioFiles.length - 3} more files across all folders...
                  </div>
                )}
              </div>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  )

  function getEmotionColor(emotion: string) {
    switch (emotion.toLowerCase()) {
      case "aggressive":
        return "bg-destructive text-destructive-foreground"
      case "distressed":
        return "bg-secondary text-secondary-foreground"
      case "alert":
        return "bg-chart-2 text-white"
      case "calm":
        return "bg-chart-4 text-white"
      default:
        return "bg-muted text-muted-foreground"
    }
  }

  function getEmotionIcon(emotion: string) {
    switch (emotion.toLowerCase()) {
      case "aggressive":
        return <AlertTriangle className="h-3 w-3" />
      case "distressed":
        return <AlertTriangle className="h-3 w-3" />
      case "alert":
        return <Clock className="h-3 w-3" />
      case "calm":
        return <CheckCircle className="h-3 w-3" />
      default:
        return null
    }
  }
}

function RealTimeDetectionTab({ isOnline }: { isOnline: boolean }) {
  const { toast } = useToast()
  const [isMonitoring, setIsMonitoring] = useState(false)
  const [detectionStatus, setDetectionStatus] = useState<"idle" | "listening" | "detected" | "alert">("idle")
  const [lastDetection, setLastDetection] = useState<any>(null)
  const [alertsSent, setAlertsSent] = useState(0)
  const [simulationRunning, setSimulationRunning] = useState(false)
  const [liveDetections, setLiveDetections] = useState<any[]>([])
  const [sensorData, setSensorData] = useState({
    temperature: 28,
    humidity: 65,
    windSpeed: 12,
    visibility: 8.5,
    noiseLevel: 45,
  })

  // Prediction integration
  const [selectedAudioFile, setSelectedAudioFile] = useState<File | null>(null)
  const [predictLoading, setPredictLoading] = useState(false)
  const [predictError, setPredictError] = useState<string | null>(null)
  const [predictResult, setPredictResult] = useState<
    | {
        predicted_class: string
        confidence_scores: number[]
        saved_to_profile?: boolean
        alert_created?: boolean
        email_sent?: boolean
      }
    | null
  >(null)

  // Microphone capture
  const audioCtxRef = useRef<AudioContext | null>(null)
  const mediaStreamRef = useRef<MediaStream | null>(null)
  const sourceRef = useRef<MediaStreamAudioSourceNode | null>(null)
  const analyserRef = useRef<AnalyserNode | null>(null)
  const processorRef = useRef<ScriptProcessorNode | null>(null)
  const micLevelRef = useRef(0)
  const [micLevel, setMicLevel] = useState(0)
  const ringBufferRef = useRef<Float32Array | null>(null) // legacy, kept for level smoothing
  const ringWriteIndexRef = useRef(0)
  const ringLengthSeconds = 5
  const [micReady, setMicReady] = useState(false)
  const [isRecording, setIsRecording] = useState(false)
  const isRecordingRef = useRef(false)
  const micSegmentsRef = useRef<Float32Array[]>([])

  const initMic = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: {
          echoCancellation: false,
          noiseSuppression: false,
          autoGainControl: false,
        },
      })

      const ctx = new (window.AudioContext || (window as any).webkitAudioContext)()
      const source = ctx.createMediaStreamSource(stream)
      const analyser = ctx.createAnalyser()
      analyser.fftSize = 1024
      const processor = ctx.createScriptProcessor(4096, 1, 1)

      const ringLengthSamples = Math.floor(ringLengthSeconds * ctx.sampleRate)
      ringBufferRef.current = new Float32Array(ringLengthSamples)
      ringWriteIndexRef.current = 0

      processor.onaudioprocess = (e) => {
        const input = e.inputBuffer.getChannelData(0)
        // Write into ring buffer
        const ring = ringBufferRef.current
        if (ring) {
          let idx = ringWriteIndexRef.current
          for (let i = 0; i < input.length; i++) {
            ring[idx++] = input[i]
            if (idx >= ring.length) idx = 0
          }
          ringWriteIndexRef.current = idx
        }
        // If recording, store segment
        if (isRecordingRef.current) {
          // copy input buffer to preserve frame
          micSegmentsRef.current.push(new Float32Array(input))
        }
        // Level meter (RMS)
        let sum = 0
        for (let i = 0; i < input.length; i++) sum += input[i] * input[i]
        const rms = Math.sqrt(sum / input.length)
        micLevelRef.current = rms
      }

      // Wiring graph
      source.connect(analyser)
      analyser.connect(processor)
      processor.connect(ctx.destination)

      audioCtxRef.current = ctx
      mediaStreamRef.current = stream
      sourceRef.current = source
      analyserRef.current = analyser
      processorRef.current = processor
      setMicReady(true)

      // UI update loop for level
      let raf = 0
      const tick = () => {
        setMicLevel(micLevelRef.current)
        raf = requestAnimationFrame(tick)
      }
      raf = requestAnimationFrame(tick)

      // Store RAF id on ctx for cleanup
      ;(ctx as any)._levelRaf = raf
    } catch (err) {
      console.error("Mic init failed", err)
      setPredictError("Microphone permission or initialization failed")
    }
  }

  const cleanupMic = async () => {
    try {
      if (processorRef.current) {
        processorRef.current.disconnect()
        processorRef.current.onaudioprocess = null as any
      }
      if (analyserRef.current) analyserRef.current.disconnect()
      if (sourceRef.current) sourceRef.current.disconnect()
      if (audioCtxRef.current) {
        const raf = (audioCtxRef.current as any)._levelRaf
        if (raf) cancelAnimationFrame(raf)
        await audioCtxRef.current.close()
      }
      mediaStreamRef.current?.getTracks().forEach((t) => t.stop())
    } finally {
      audioCtxRef.current = null
      mediaStreamRef.current = null
      sourceRef.current = null
      analyserRef.current = null
      processorRef.current = null
      ringBufferRef.current = null
      ringWriteIndexRef.current = 0
      setMicReady(false)
      setMicLevel(0)
    }
  }

  const buildWavFromRing = (): Blob | null => {
    const ring = ringBufferRef.current
    const ctx = audioCtxRef.current
    if (!ring || !ctx) return null
    const sampleRate = ctx.sampleRate
    // Reconstruct linear PCM samples from ring buffer (last N seconds)
    const out = new Float32Array(ring.length)
    const writeIdx = ringWriteIndexRef.current
    const tailLen = ring.length - writeIdx
    out.set(ring.subarray(writeIdx), 0)
    out.set(ring.subarray(0, writeIdx), tailLen)

    // Convert to 16-bit PCM WAV
    const buffer = new ArrayBuffer(44 + out.length * 2)
    const view = new DataView(buffer)

    const writeString = (offset: number, str: string) => {
      for (let i = 0; i < str.length; i++) view.setUint8(offset + i, str.charCodeAt(i))
    }

    const numChannels = 1
    const bytesPerSample = 2
    const blockAlign = numChannels * bytesPerSample
    const byteRate = sampleRate * blockAlign

    writeString(0, "RIFF")
    view.setUint32(4, 36 + out.length * bytesPerSample, true)
    writeString(8, "WAVE")
    writeString(12, "fmt ")
    view.setUint32(16, 16, true) // PCM chunk size
    view.setUint16(20, 1, true) // audio format PCM
    view.setUint16(22, numChannels, true)
    view.setUint32(24, sampleRate, true)
    view.setUint32(28, byteRate, true)
    view.setUint16(32, blockAlign, true)
    view.setUint16(34, 8 * bytesPerSample, true) // bits per sample
    writeString(36, "data")
    view.setUint32(40, out.length * bytesPerSample, true)

    let offset = 44
    for (let i = 0; i < out.length; i++, offset += 2) {
      let s = Math.max(-1, Math.min(1, out[i]))
      view.setInt16(offset, s < 0 ? s * 0x8000 : s * 0x7fff, true)
    }

    return new Blob([view], { type: "audio/wav" })
  }

  const buildWavFromFloat32 = (samples: Float32Array, sampleRate: number): Blob => {
    const buffer = new ArrayBuffer(44 + samples.length * 2)
    const view = new DataView(buffer)
    const writeString = (offset: number, str: string) => {
      for (let i = 0; i < str.length; i++) view.setUint8(offset + i, str.charCodeAt(i))
    }
    const numChannels = 1
    const bytesPerSample = 2
    const blockAlign = numChannels * bytesPerSample
    const byteRate = sampleRate * blockAlign

    writeString(0, "RIFF")
    view.setUint32(4, 36 + samples.length * bytesPerSample, true)
    writeString(8, "WAVE")
    writeString(12, "fmt ")
    view.setUint32(16, 16, true)
    view.setUint16(20, 1, true)
    view.setUint16(22, numChannels, true)
    view.setUint32(24, sampleRate, true)
    view.setUint32(28, byteRate, true)
    view.setUint16(32, blockAlign, true)
    view.setUint16(34, 16, true)
    writeString(36, "data")
    view.setUint32(40, samples.length * bytesPerSample, true)

    let offset = 44
    for (let i = 0; i < samples.length; i++, offset += 2) {
      let s = Math.max(-1, Math.min(1, samples[i]))
      view.setInt16(offset, s < 0 ? s * 0x8000 : s * 0x7fff, true)
    }
    return new Blob([view], { type: "audio/wav" })
  }

  const handleFileChange = (files: FileList | null) => {
    setPredictError(null)
    setPredictResult(null)
    if (!files || files.length === 0) {
      setSelectedAudioFile(null)
      return
    }
    const file = files[0]
    setSelectedAudioFile(file)
  }

  const handleTriggerDetection = () => {
    if (!isMonitoring) return
    setPredictError(null)
    setPredictResult(null)
    // Start fresh recording session
    micSegmentsRef.current = []
    isRecordingRef.current = true
    setIsRecording(true)
  }

  const finalizeRecordingAndPredict = async () => {
    // Determine source: if a file is selected, use it; else use recorded mic segments
    try {
      setPredictLoading(true)
      setPredictError(null)

      const formData = new FormData()
      if (selectedAudioFile) {
        formData.append("file", selectedAudioFile)
      } else {
        // Concatenate mic segments
        const segments = micSegmentsRef.current
        const ctx = audioCtxRef.current
        if (!segments.length || !ctx) throw new Error("No recorded audio available")
        let total = 0
        for (const seg of segments) total += seg.length
        const merged = new Float32Array(total)
        let offset = 0
        for (const seg of segments) {
          merged.set(seg, offset)
          offset += seg.length
        }
        const wav = buildWavFromFloat32(merged, ctx.sampleRate)
        formData.append("file", wav, "session-capture.wav")
      }

      const resp = await fetch('/api/predict', { method: "POST", body: formData })
      if (!resp.ok) {
        const errorData = await resp.json().catch(() => ({ error: 'Unknown error' }))
        throw new Error(errorData.error || `Request failed with status ${resp.status}`)
      }
      const data = await resp.json()
      setPredictResult({
        predicted_class: data.predicted_class,
        confidence_scores: Array.isArray(data.confidence_scores) ? data.confidence_scores : [],
        saved_to_profile: data.saved_to_profile,
        alert_created: data.alert_created,
        email_sent: data.email_sent
      })

      // Show success toast with comprehensive feedback
      const toastMessage = []
      toastMessage.push(`Wildlife detected: ${data.predicted_class}`)
      if (data.saved_to_profile) toastMessage.push("Detection saved to profile")
      if (data.alert_created) toastMessage.push("Alert created successfully")
      if (data.email_sent) toastMessage.push("Email notification sent")
      
      toast({
        title: "🐾 Wildlife Detection Complete",
        description: toastMessage.join(" • "),
        variant: "default"
      })

      const audioName = selectedAudioFile?.name || "session-capture.wav"
      const detection = {
        id: `predict-${Date.now()}`,
        animal: data.predicted_class || "Unknown",
        behavior: "Detected",
        confidence: Math.round(((data.confidence_scores?.[0] ?? 0) as number) * 100) || 95,
        location: selectedAudioFile ? "Uploaded Audio" : "Microphone Session",
        riskLevel: "Medium",
        description: "Prediction received from Flask /predict",
        sensorId: selectedAudioFile ? "UPLOAD-CLIENT" : "MIC-CLIENT",
        audioSignature: audioName,
        timestamp: new Date(),
        processed: true,
        alertCreated: data.alert_created,
        emailSent: data.email_sent,
      }
      setLastDetection(detection)
      setDetectionStatus("detected")
      setLiveDetections((prev) => [detection, ...prev.slice(0, 9)])
    } catch (err: any) {
      setPredictError(err?.message || "Prediction failed")
    } finally {
      setPredictLoading(false)
      // reset recording state
      isRecordingRef.current = false
      setIsRecording(false)
      micSegmentsRef.current = []
    }
  }

  const detectionScenarios = [
    // {
    //   id: "tiger-aggressive-km15",
    //   animal: "Bengal Tiger",
    //   behavior: "Aggressive",
    //   confidence: 94,
    //   location: "Highway KM 15.2 (Bandipur Core)",
    //   coordinates: { lat: 11.7401, lng: 76.6869 },
    //   riskLevel: "Critical",
    //   description: "Adult male tiger showing territorial aggression near vehicle corridor",
    //   sensorId: "BNP-SENSOR-15A",
    //   audioSignature: "Low frequency roar, 114dB, 3.2s duration",
    // },
    // {
    //   id: "elephant-herd-km8",
    //   animal: "Asian Elephant Herd",
    //   behavior: "Distressed",
    //   confidence: 96,
    //   location: "Highway KM 8.7 (Elephant Corridor)",
    //   coordinates: { lat: 11.7301, lng: 76.6769 },
    //   riskLevel: "Critical",
    //   description: "Matriarchal herd with calves blocking highway, showing distress signals",
    //   sensorId: "BNP-SENSOR-08B",
    //   audioSignature: "Alarm trumpets, 117dB, multiple sources",
    // },
    // {
    //   id: "leopard-alert-km22",
    //   animal: "Indian Leopard",
    //   behavior: "Alert",
    //   confidence: 88,
    //   location: "Highway KM 22.1 (Rocky Outcrop)",
    //   coordinates: { lat: 11.7601, lng: 76.7069 },
    //   riskLevel: "High",
    //   description: "Leopard on elevated position monitoring vehicle movement",
    //   sensorId: "BNP-SENSOR-22C",
    //   audioSignature: "Territorial call, 88dB, 3.4s duration",
    // },
    // {
    //   id: "gaur-group-km11",
    //   animal: "Indian Gaur Group",
    //   behavior: "Aggressive",
    //   confidence: 91,
    //   location: "Highway KM 11.5 (Grassland Edge)",
    //   coordinates: { lat: 11.7351, lng: 76.6819 },
    //   riskLevel: "High",
    //   description: "Dominant bull showing aggressive posturing near grazing area",
    //   sensorId: "BNP-SENSOR-11D",
    //   audioSignature: "Warning bellow, 98dB, 2.9s duration",
    // },
    // {
    //   id: "sloth-bear-km18",
    //   animal: "Sloth Bear",
    //   behavior: "Defensive",
    //   confidence: 85,
    //   location: "Highway KM 18.3 (Termite Mound Area)",
    //   coordinates: { lat: 11.7501, lng: 76.6969 },
    //   riskLevel: "Medium",
    //   description: "Mother with cubs showing defensive behavior",
    //   sensorId: "BNP-SENSOR-18E",
    //   audioSignature: "Defensive roar, 105dB, 3.8s duration",
    // },
  ]

  useEffect(() => {
    if (!isMonitoring) return

    const interval = setInterval(() => {
      setSensorData((prev) => ({
        temperature: prev.temperature + (Math.random() - 0.5) * 2,
        humidity: Math.max(30, Math.min(90, prev.humidity + (Math.random() - 0.5) * 5)),
        windSpeed: Math.max(0, prev.windSpeed + (Math.random() - 0.5) * 3),
        visibility: Math.max(1, Math.min(10, prev.visibility + (Math.random() - 0.5) * 0.5)),
        noiseLevel: Math.max(30, Math.min(80, prev.noiseLevel + (Math.random() - 0.5) * 10)),
      }))

      // Simulate random detections
      if (Math.random() < 0.1) {
        const scenario = detectionScenarios[Math.floor(Math.random() * detectionScenarios.length)]
        const detection = {
          ...scenario,
          timestamp: new Date(),
          id: `live-${Date.now()}`,
          processed: false,
        }
        setLiveDetections((prev) => [detection, ...prev.slice(0, 9)])
      }
    }, 3000)

    return () => clearInterval(interval)
  }, [isMonitoring])

  const startMonitoring = () => {
    setIsMonitoring(true)
    setDetectionStatus("listening")
    console.log("[v0] Started real-time monitoring system")
    initMic()
  }

  const stopMonitoring = async () => {
    setIsMonitoring(false)
    setSimulationRunning(false)
    console.log("[v0] Stopped monitoring system")
    // If we were recording, finalize and predict before cleanup
    if (isRecordingRef.current || isRecording) {
      await finalizeRecordingAndPredict()
    }
    setDetectionStatus("idle")
    await cleanupMic()
  }

  const simulateDetection = () => {
    if (!isMonitoring) return

    setSimulationRunning(true)
    setDetectionStatus("listening")

    const detectionDelay = Math.random() * 3000 + 2000

    setTimeout(() => {
      const randomScenario = detectionScenarios[Math.floor(Math.random() * detectionScenarios.length)]
      const detection = {
        ...randomScenario,
        timestamp: new Date(),
        id: `detection-${Date.now()}`,
        weatherConditions: { ...sensorData },
        responseTeam: "Ranger Team Alpha",
        estimatedResponseTime: "3-5 minutes",
      }

      setLastDetection(detection)
      setDetectionStatus("detected")

      if (detection.riskLevel === "Critical" || detection.riskLevel === "High") {
        setTimeout(() => {
          setDetectionStatus("alert")
          setAlertsSent((prev) => prev + 1)
          console.log("[v0] High-risk alert triggered:", detection.animal)

          setTimeout(() => {
            setDetectionStatus("listening")
            setSimulationRunning(false)
          }, 4000)
        }, 1500)
      } else {
        setTimeout(() => {
          setDetectionStatus("listening")
          setSimulationRunning(false)
        }, 2000)
      }
    }, detectionDelay)
  }

  const detectionStatusColor = (status: string) => {
    switch (status) {
      case "idle":
        return "text-muted-foreground"
      case "listening":
        return "text-chart-4"
      case "detected":
        return "text-chart-2"
      case "alert":
        return "text-destructive"
      default:
        return "text-muted-foreground"
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-foreground mb-2">Real-Time Wildlife Detection System</h2>
        <p className="text-muted-foreground">
          Advanced AI-powered detection with live sensor network across Bandipur National Park
        </p>
      </div>

      {/* Enhanced Control Panel */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Radio className="h-5 w-5" />
              <span>Detection Control</span>
            </CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            <div className="flex items-center justify-between">
              <span className="font-medium">System Status:</span>
              <div className="flex items-center space-x-2">
                <Badge className={detectionStatusColor(detectionStatus)}>
                  {detectionStatus.charAt(0).toUpperCase() + detectionStatus.slice(1)}
                </Badge>
                {isOnline ? (
                  <Satellite className="h-4 w-4 text-chart-4" />
                ) : (
                  <WifiOff className="h-4 w-4 text-destructive" />
                )}
              </div>
            </div>

            <div className="space-y-2">
              {!isMonitoring ? (
                <Button
                  onClick={startMonitoring}
                  className="w-full bg-primary hover:bg-primary/90"
                  disabled={!isOnline}
                >
                  <Radio className="h-4 w-4 mr-2" />
                  Start Real-Time Monitoring
                </Button>
              ) : (
                <div className="space-y-2">
                  {/* Mic level meter */}
                  {micReady && (
                    <div className="w-full bg-muted rounded h-2 overflow-hidden">
                      <div
                        className="h-2 bg-chart-4 transition-[width]"
                        style={{ width: `${Math.min(100, Math.round(micLevel * 200))}%` }}
                      />
                    </div>
                  )}
                  {!micReady && (
                    <Button variant="outline" className="w-full" onClick={initMic}>
                      Enable Microphone
                    </Button>
                  )}
                  <div className="space-y-2">
                    <input
                      id="detection-audio-upload"
                      type="file"
                      accept="audio/*"
                      className="hidden"
                      onChange={(e) => handleFileChange(e.target.files)}
                    />
                    <label htmlFor="detection-audio-upload" className="w-full">
                      <Button variant="outline" className="w-full">
                        <Upload className="h-4 w-4 mr-2" />
                        {selectedAudioFile ? "Change Audio File" : "Select Audio File"}
                      </Button>
                    </label>
                    {selectedAudioFile && (
                      <div className="text-xs text-muted-foreground truncate">
                        Selected: {selectedAudioFile.name}
                      </div>
                    )}
                  </div>
                  <Button
                    onClick={handleTriggerDetection}
                    disabled={predictLoading || !isOnline || isRecording}
                    className="w-full bg-chart-2 hover:bg-chart-2/90 text-white"
                  >
                    {isRecording ? (
                      <>
                        <AlertTriangle className="h-4 w-4 mr-2" />
                        Recording...
                      </>
                    ) : predictLoading ? (
                      <div className="flex items-center space-x-2">
                        <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                        <span>Processing Detection...</span>
                      </div>
                    ) : (
                      <>
                        <AlertTriangle className="h-4 w-4 mr-2" />
                        Trigger Detection Event (Start Recording)
                      </>
                    )}
                  </Button>
                  <Button
                    onClick={finalizeRecordingAndPredict}
                    disabled={
                      predictLoading ||
                      !isOnline ||
                      (!selectedAudioFile && micSegmentsRef.current.length === 0 && !isRecording)
                    }
                    className="w-full bg-primary hover:bg-primary/90 text-white"
                  >
                    {predictLoading ? (
                      <div className="flex items-center space-x-2">
                        <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                        <span>Processing Prediction...</span>
                      </div>
                    ) : (
                      <>Predict Now</>
                    )}
                  </Button>
                  <Button onClick={stopMonitoring} variant="outline" className="w-full bg-transparent">
                    Stop Monitoring
                  </Button>
                </div>
              )}
            </div>

            {(predictError || predictResult) && (
              <div className="p-3 bg-muted rounded-lg space-y-2">
                {predictError && (
                  <div className="text-sm text-destructive">{predictError}</div>
                )}
                {predictResult && (
                  <div className="space-y-2 text-sm">
                    <div className="flex items-center justify-between">
                      <span><strong>Predicted Class:</strong> {predictResult.predicted_class}</span>
                      {predictResult.saved_to_profile && (
                        <Badge variant="outline" className="bg-green-100 text-green-800">
                          Saved
                        </Badge>
                      )}
                    </div>
                    {predictResult.confidence_scores.length > 0 && (
                      <div className="text-xs overflow-hidden text-muted-foreground">
                        Confidence: {predictResult.confidence_scores.map((v) => (typeof v === "number" ? (v * 100).toFixed(1) + "%" : String(v))).join(", ")}
                      </div>
                    )}
                    <div className="grid grid-cols-2 gap-2 mt-2">
                      <div className="flex items-center space-x-2">
                        <div className={`w-2 h-2 rounded-full ${predictResult.alert_created ? 'bg-green-500' : 'bg-gray-300'}`}></div>
                        <span className="text-xs">Alert {predictResult.alert_created ? 'Created' : 'Not Created'}</span>
                      </div>
                      <div className="flex items-center space-x-2">
                        <div className={`w-2 h-2 rounded-full ${predictResult.email_sent ? 'bg-blue-500' : 'bg-gray-300'}`}></div>
                        <span className="text-xs">Email {predictResult.email_sent ? 'Sent' : 'Not Sent'}</span>
                      </div>
                    </div>
                  </div>
                )}
              </div>
            )}

            {isMonitoring && (
              <div className="p-3 bg-muted rounded-lg">
                <div className="flex items-center space-x-2 text-sm">
                  <div className="w-2 h-2 bg-chart-4 rounded-full animate-pulse"></div>
                  <span>15 sensors active across highway corridor</span>
                </div>
                <div className="text-xs text-muted-foreground mt-1">
                  AI processing: {Math.floor(Math.random() * 50 + 150)} audio samples/min
                </div>
              </div>
            )}
          </CardContent>
        </Card>

        {/* <Card>
          <CardHeader>
            <CardTitle className="flex items-center space-x-2">
              <Activity className="h-5 w-5" />
              <span>Environmental Conditions</span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-3">
              <div className="flex justify-between">
                <span className="text-sm">Temperature</span>
                <span className="text-sm font-medium">{sensorData.temperature.toFixed(1)}°C</span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm">Humidity</span>
                <span className="text-sm font-medium">{sensorData.humidity.toFixed(0)}%</span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm">Wind Speed</span>
                <span className="text-sm font-medium">{sensorData.windSpeed.toFixed(1)} km/h</span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm">Visibility</span>
                <span className="text-sm font-medium">{sensorData.visibility.toFixed(1)} km</span>
              </div>
              <div className="flex justify-between">
                <span className="text-sm">Ambient Noise</span>
                <span className="text-sm font-medium">{sensorData.noiseLevel.toFixed(0)} dB</span>
              </div>
            </div>
          </CardContent>
        </Card> */}

        <Card>
          <CardHeader>
            <CardTitle>System Performance</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 gap-4">
              <div className="text-center">
                <div className="text-2xl font-bold text-primary">{isMonitoring ? "15/15" : "0/15"}</div>
                <div className="text-sm text-muted-foreground">Sensors Online</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-secondary">{alertsSent}</div>
                <div className="text-sm text-muted-foreground">Alerts Today</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-chart-4">{liveDetections.length}</div>
                <div className="text-sm text-muted-foreground">Live Detections</div>
              </div>
              <div className="text-center">
                <div className="text-2xl font-bold text-chart-2">99.2%</div>
                <div className="text-sm text-muted-foreground">Uptime</div>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Audio Distance Map */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <MapPin className="h-5 w-5" />
            <span>Audio Source Distance Map</span>
          </CardTitle>
          <CardDescription>Wildlife detection locations mapped by confidence scores and estimated distances</CardDescription>
        </CardHeader>
        <CardContent>
          <AudioDistanceMap 
            liveDetections={liveDetections}
            lastDetection={lastDetection}
            predictResult={predictResult}
          />
        </CardContent>
      </Card>

      {/* Live Detection Display */}
      {lastDetection && (
        <Card className="border-l-4 border-l-secondary">
          <CardHeader>
            <CardTitle className="flex items-center justify-between">
              <span className="flex items-center space-x-2">
                <AlertTriangle className="h-5 w-5 text-secondary" />
                <span>Latest Detection</span>
              </span>
              <Badge className={getRiskLevelColor(lastDetection.riskLevel)}>{lastDetection.riskLevel} Risk</Badge>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div className="space-y-2">
                <div>
                  <strong>Animal:</strong> {lastDetection.animal}
                </div>
                <div>
                  <strong>Behavior:</strong> {lastDetection.behavior}
                </div>
                <div>
                  <strong>Location:</strong> {lastDetection.location}
                </div>
                <div>
                  <strong>Confidence:</strong> {lastDetection.confidence}%
                </div>
                <div>
                  <strong>Sensor ID:</strong> {lastDetection.sensorId}
                </div>
                <div>
                  <strong>Audio Signature:</strong> {lastDetection.audioSignature}
                </div>
              </div>
              <div className="space-y-2">
                <div>
                  <strong>Time:</strong> {lastDetection.timestamp.toLocaleTimeString()}
                </div>
                <div>
                  <strong>Description:</strong> {lastDetection.description}
                </div>
                <div>
                  {/* <strong>Weather:</strong>
                  <ul className="list-disc pl-5 text-sm text-muted-foreground">
                    <li>Temperature: {lastDetection.weatherConditions?.temperature.toFixed(1)}°C</li>
                    <li>Humidity: {lastDetection.weatherConditions?.humidity.toFixed(0)}%</li>
                    <li>Wind: {lastDetection.weatherConditions?.windSpeed.toFixed(1)} km/h</li>
                    <li>Visibility: {lastDetection.weatherConditions?.visibility.toFixed(1)} km</li>
                    <li>Noise: {lastDetection.weatherConditions?.noiseLevel.toFixed(0)} dB</li>
                  </ul> */}
                </div>
                {/* <div>
                  <strong>Response Team:</strong> {lastDetection.responseTeam}
                </div>
                <div>
                  <strong>Estimated Arrival:</strong> {lastDetection.estimatedResponseTime}
                </div> */}
                {detectionStatus === "alert" && (
                  <div className="mt-3 p-2 bg-destructive/10 border border-destructive/20 rounded">
                    <div className="flex items-center space-x-2 text-destructive text-sm">
                      <Bell className="h-4 w-4" />
                      <span>Alert notifications sent to rangers and nearby residents</span>
                    </div>
                  </div>
                )}
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Live Detections Feed */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center space-x-2">
            <Activity className="h-5 w-5" />
            <span>Live Detection Feed</span>
          </CardTitle>
          <CardDescription>Recent wildlife detections from sensor network</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {liveDetections.map((detection) => (
              <div
                key={detection.id}
                className="border border-border rounded-lg p-4 hover:bg-muted/50 transition-colors"
              >
                <div className="flex items-start justify-between mb-3">
                  <div className="flex items-center space-x-3">
                    <div className="flex flex-col items-center">
                      <AlertTriangle className="h-5 w-5 text-secondary" />
                      <div className="text-xs text-muted-foreground mt-1">
                        {detection.timestamp.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
                      </div>
                    </div>
                    <div>
                      <div className="font-medium text-foreground">{detection.animal}</div>
                      <div className="text-sm text-muted-foreground">{detection.location}</div>
                    </div>
                  </div>
                  <Badge className={getRiskLevelColor(detection.riskLevel)}>{detection.riskLevel}</Badge>
                </div>

                <div className="text-sm text-muted-foreground bg-muted/50 p-3 rounded">
                  <strong>Description:</strong> {detection.description}
                </div>
              </div>
            ))}

            {liveDetections.length === 0 && (
              <div className="text-center py-8 text-muted-foreground">
                <Radio className="h-12 w-12 mx-auto mb-4 opacity-50" />
                <div>No recent detections</div>
                <div className="text-sm">System is actively monitoring</div>
              </div>
            )}
          </div>
        </CardContent>
      </Card>

      {/* Alert Simulation */}
      {detectionStatus === "alert" && (
        <Card className="bg-destructive/5 border-destructive">
          <CardHeader>
            <CardTitle className="flex items-center space-x-2 text-destructive">
              <Bell className="h-5 w-5" />
              <span>WILDLIFE CONFLICT ALERT</span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="p-4 bg-destructive text-destructive-foreground rounded-lg">
                <div className="font-bold">IMMEDIATE ACTION REQUIRED</div>
                <div>High-risk wildlife detected near highway. Authorities have been notified.</div>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <h4 className="font-semibold">Notifications Sent:</h4>
                  <div className="space-y-1 text-sm">
                    <div className="flex items-center space-x-2">
                      <CheckCircle className="h-4 w-4 text-chart-4" />
                      <span>Forest Range Officer - SMS</span>
                    </div>
                    <div className="flex items-center space-x-2">
                      <CheckCircle className="h-4 w-4 text-chart-4" />
                      <span>Highway Patrol - Radio</span>
                    </div>
                    <div className="flex items-center space-x-2">
                      <CheckCircle className="h-4 w-4 text-chart-4" />
                      <span>Local Residents - Mobile App</span>
                    </div>
                    <div className="flex items-center space-x-2">
                      <CheckCircle className="h-4 w-4 text-chart-4" />
                      <span>Emergency Services - Email</span>
                    </div>
                  </div>
                </div>

                <div className="space-y-2">
                  <h4 className="font-semibold">Recommended Actions:</h4>
                  <div className="space-y-1 text-sm">
                    <div>• Reduce vehicle speed in the area</div>
                    <div>• Avoid stopping or getting out of vehicles</div>
                    <div>• Report any sightings to authorities</div>
                    <div>• Follow ranger instructions if present</div>
                  </div>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>
      )}

      {/* Detection Scenarios */}
      <Card>
        <CardHeader>
          <CardTitle>Available Detection Scenarios</CardTitle>
          <CardDescription>Pre-configured scenarios for testing the alert system</CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {detectionScenarios.map((scenario) => (
              <div key={scenario.id} className="p-4 border border-border rounded-lg">
                <div className="flex items-center justify-between mb-2">
                  <div className="font-medium">{scenario.animal}</div>
                  <Badge className={getRiskLevelColor(scenario.riskLevel)}>{scenario.riskLevel}</Badge>
                </div>
                <div className="text-sm text-muted-foreground space-y-1">
                  <div>
                    <strong>Behavior:</strong> {scenario.behavior}
                  </div>
                  <div>
                    <strong>Location:</strong> {scenario.location}
                  </div>
                  <div>
                    <strong>Confidence:</strong> {scenario.confidence}%
                  </div>
                  <div>{scenario.description}</div>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

function LiveBandipurMapTab() {
  const [showConflictZones, setShowConflictZones] = useState(true)
  const [showTrafficFlow, setShowTrafficFlow] = useState(true)
  const [showWildlifeTracking, setShowWildlifeTracking] = useState(true)
  const [selectedZone, setSelectedZone] = useState<string | null>(null)
  const [mapView, setMapView] = useState("satellite")
  const [realTimeAnimals, setRealTimeAnimals] = useState([
    {
      id: "tiger-001",
      species: "Bengal Tiger",
      name: "Bandipur Alpha Male",
      coordinates: { lat: 11.7401, lng: 76.4419 },
      lastSeen: new Date(Date.now() - 1000 * 60 * 15),
      status: "Active",
      riskLevel: "High",
      territory: "Zone A - Dense Forest",
      collarId: "TGR-BP-001",
      speed: "2.3 km/h",
      direction: "Northeast",
    },
    {
      id: "elephant-herd-001",
      species: "Asian Elephant",
      name: "Matriarch Herd",
      coordinates: { lat: 11.7289, lng: 76.4521 },
      lastSeen: new Date(Date.now() - 1000 * 60 * 8),
      status: "Moving",
      riskLevel: "Critical",
      territory: "Highway Corridor",
      collarId: "ELE-BP-003",
      speed: "4.1 km/h",
      direction: "Towards Highway",
    },
    {
      id: "leopard-002",
      species: "Indian Leopard",
      name: "Spotted Shadow",
      coordinates: { lat: 11.7356, lng: 76.4387 },
      lastSeen: new Date(Date.now() - 1000 * 60 * 25),
      status: "Resting",
      riskLevel: "Medium",
      territory: "Rocky Outcrops",
      collarId: "LEO-BP-007",
      speed: "0 km/h",
      direction: "Stationary",
    },
  ])

  useEffect(() => {
    const interval = setInterval(() => {
      setRealTimeAnimals((prev) =>
        prev.map((animal) => ({
          ...animal,
          coordinates: {
            lat: animal.coordinates.lat + (Math.random() - 0.5) * 0.001,
            lng: animal.coordinates.lng + (Math.random() - 0.5) * 0.001,
          },
          lastSeen: new Date(),
          speed: `${(Math.random() * 5).toFixed(1)} km/h`,
          direction: ["North", "Northeast", "East", "Southeast", "South", "Southwest", "West", "Northwest"][
            Math.floor(Math.random() * 8)
          ],
        })),
      )
    }, 10000)

    return () => clearInterval(interval)
  }, [])

  const conflictZones = [
    {
      id: "zone-highway-km-12",
      name: "Highway KM 12-15 Elephant Crossing",
      coordinates: { lat: 11.7401, lng: 76.4419 },
      riskLevel: "Critical",
      incidents: 23,
      lastIncident: "2 days ago",
      type: "Elephant Crossing",
      mitigation: "Speed Bumps, Warning Signs, Night Patrol",
    },
    {
      id: "zone-highway-km-8",
      name: "Highway KM 8-10 Tiger Territory",
      coordinates: { lat: 11.7289, lng: 76.4521 },
      riskLevel: "High",
      incidents: 15,
      lastIncident: "1 week ago",
      type: "Tiger Territory Overlap",
      mitigation: "Motion Sensors, Audio Deterrents",
    },
    {
      id: "zone-highway-km-18",
      name: "Highway KM 18-20 Leopard Ambush Zone",
      coordinates: { lat: 11.7356, lng: 76.4387 },
      riskLevel: "Medium",
      incidents: 8,
      lastIncident: "3 weeks ago",
      type: "Leopard Hunting Ground",
      mitigation: "Vegetation Clearance, Lighting",
    },
  ]

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h2 className="text-2xl font-bold text-green-800 mb-2">🗺️ Live Bandipur-Mysore Wildlife Mapping</h2>
        <p className="text-green-600">Real-time wildlife tracking with GPS coordinates and conflict zone analysis</p>
      </div>

      {/* Real-time Status Bar */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card className="border-green-200 bg-green-50">
          <CardContent className="p-4">
            <div className="flex items-center space-x-2">
              <div className="w-3 h-3 bg-green-500 rounded-full animate-pulse"></div>
              <span className="text-sm font-medium text-green-800">Live Tracking Active</span>
            </div>
            <div className="text-2xl font-bold text-green-700 mt-1">{realTimeAnimals.length}</div>
            <div className="text-xs text-green-600">Animals Monitored</div>
          </CardContent>
        </Card>

        <Card className="border-orange-200 bg-orange-50">
          <CardContent className="p-4">
            <div className="flex items-center space-x-2">
              <AlertTriangle className="h-4 w-4 text-orange-600" />
              <span className="text-sm font-medium text-orange-800">High Risk Zones</span>
            </div>
            <div className="text-2xl font-bold text-orange-700 mt-1">
              {conflictZones.filter((z) => z.riskLevel === "Critical" || z.riskLevel === "High").length}
            </div>
            <div className="text-xs text-orange-600">Active Alerts</div>
          </CardContent>
        </Card>

        <Card className="border-blue-200 bg-blue-50">
          <CardContent className="p-4">
            <div className="flex items-center space-x-2">
              <MapPin className="h-4 w-4 text-blue-600" />
              <span className="text-sm font-medium text-blue-800">GPS Accuracy</span>
            </div>
            <div className="text-2xl font-bold text-blue-700 mt-1">±2m</div>
            <div className="text-xs text-blue-600">Real-time Precision</div>
          </CardContent>
        </Card>

        <Card className="border-purple-200 bg-purple-50">
          <CardContent className="p-4">
            <div className="flex items-center space-x-2">
              <Clock className="h-4 w-4 text-purple-600" />
              <span className="text-sm font-medium text-purple-800">Last Update</span>
            </div>
            <div className="text-2xl font-bold text-purple-700 mt-1">Live</div>
            <div className="text-xs text-purple-600">Auto-refresh: 10s</div>
          </CardContent>
        </Card>
      </div>

      {/* Enhanced Map Interface */}
      <Card className="border-green-200">
        <CardHeader>
          <div className="flex items-center justify-between">
            <CardTitle className="text-green-800">Interactive Bandipur-Mysore Highway Map</CardTitle>
            <div className="flex items-center space-x-2">
              <Badge className="bg-green-600 text-white">Coordinates: 11.7401°N, 76.4419°E</Badge>
              <Button
                variant="outline"
                size="sm"
                onClick={() => setMapView(mapView === "satellite" ? "terrain" : "satellite")}
                className="border-green-300 text-green-700"
              >
                {mapView === "satellite" ? "Terrain View" : "Satellite View"}
              </Button>
            </div>
          </div>
        </CardHeader>
        <CardContent>
          {/* Map Controls */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
            <Card className="border-green-200">
              <CardHeader className="pb-2">
                <CardTitle className="text-sm text-green-800">Map Layers</CardTitle>
              </CardHeader>
              <CardContent className="space-y-2">
                <div className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    id="conflict-zones"
                    checked={showConflictZones}
                    onChange={(e) => setShowConflictZones(e.target.checked)}
                    className="rounded"
                  />
                  <label htmlFor="conflict-zones" className="text-sm text-green-700">
                    Conflict Zones
                  </label>
                </div>
                <div className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    id="traffic-flow"
                    checked={showTrafficFlow}
                    onChange={(e) => setShowTrafficFlow(e.target.checked)}
                    className="rounded"
                  />
                  <label htmlFor="traffic-flow" className="text-sm text-green-700">
                    Traffic Flow
                  </label>
                </div>
                <div className="flex items-center space-x-2">
                  <input
                    type="checkbox"
                    id="wildlife-tracking"
                    checked={showWildlifeTracking}
                    onChange={(e) => setShowWildlifeTracking(e.target.checked)}
                    className="rounded"
                  />
                  <label htmlFor="wildlife-tracking" className="text-sm text-green-700">
                    Live Animals
                  </label>
                </div>
              </CardContent>
            </Card>

            <Card className="border-green-200">
              <CardHeader className="pb-2">
                <CardTitle className="text-sm text-green-800">Highway Status</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-2">
                  <div className="flex justify-between text-sm">
                    <span className="text-green-700">Traffic Density</span>
                    <Badge variant="outline" className="bg-yellow-100 text-yellow-800">
                      Medium
                    </Badge>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-green-700">Speed Limit</span>
                    <span className="font-medium text-green-800">40 km/h</span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-green-700">Night Patrol</span>
                    <Badge className="bg-green-600 text-white">Active</Badge>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card className="border-green-200">
              <CardHeader className="pb-2">
                <CardTitle className="text-sm text-green-800">Weather Conditions</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-2">
                  <div className="flex justify-between text-sm">
                    <span className="text-green-700">Temperature</span>
                    <span className="font-medium text-green-800">24°C</span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-green-700">Visibility</span>
                    <span className="font-medium text-green-800">Good</span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-green-700">Moon Phase</span>
                    <span className="font-medium text-green-800">🌕 Full</span>
                  </div>
                </div>
              </CardContent>
            </Card>

            <Card className="border-green-200">
              <CardHeader className="pb-2">
                <CardTitle className="text-sm text-green-800">Emergency Contacts</CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-1 text-xs">
                  <div className="text-green-700">
                    Forest Dept: <span className="font-medium">+91-8212-252525</span>
                  </div>
                  <div className="text-green-700">
                    Highway Patrol: <span className="font-medium">+91-8212-100100</span>
                  </div>
                  <div className="text-green-700">
                    Emergency: <span className="font-medium">112</span>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Simulated Map Display */}
          <div className="relative bg-green-100 rounded-lg border-2 border-green-300 h-96 overflow-hidden">
            {/* Map Background */}
            <div className="absolute inset-0 bg-gradient-to-br from-green-200 via-green-300 to-green-400 opacity-50"></div>

            {/* Highway Route */}
            <div className="absolute top-1/2 left-0 right-0 h-8 bg-gray-600 transform -translate-y-1/2 opacity-80">
              <div className="absolute inset-0 flex items-center justify-center">
                <div className="text-white text-xs font-bold">NH-212 Bandipur-Mysore Highway</div>
              </div>
              {/* Highway Markers */}
              <div className="absolute left-1/4 top-0 bottom-0 w-px bg-yellow-400"></div>
              <div className="absolute left-2/4 top-0 bottom-0 w-px bg-yellow-400"></div>
              <div className="absolute left-3/4 top-0 bottom-0 w-px bg-yellow-400"></div>
            </div>

            {/* Real-time Animals */}
            {showWildlifeTracking &&
              realTimeAnimals.map((animal) => (
                <div
                  key={animal.id}
                  className="absolute transform -translate-x-1/2 -translate-y-1/2 cursor-pointer"
                  style={{
                    left: `${((animal.coordinates.lng - 76.43) / 0.03) * 100}%`,
                    top: `${((11.75 - animal.coordinates.lat) / 0.03) * 100}%`,
                  }}
                  onClick={() => setSelectedZone(selectedZone === animal.id ? null : animal.id)}
                >
                  <div
                    className={`w-4 h-4 rounded-full border-2 border-white shadow-lg animate-pulse ${
                      animal.species === "Bengal Tiger"
                        ? "bg-orange-500"
                        : animal.species === "Asian Elephant"
                          ? "bg-gray-600"
                          : "bg-yellow-600"
                    }`}
                  >
                    <div className="absolute -top-8 left-1/2 transform -translate-x-1/2 whitespace-nowrap">
                      <div className="bg-white px-2 py-1 rounded shadow text-xs font-medium border">
                        {animal.species === "Bengal Tiger" ? "🐅" : animal.species === "Asian Elephant" ? "🐘" : "🐆"}{" "}
                        {animal.name}
                      </div>
                    </div>
                  </div>
                </div>
              ))}

            {/* Conflict Zones */}
            {showConflictZones &&
              conflictZones.map((zone) => (
                <div
                  key={zone.id}
                  className="absolute transform -translate-x-1/2 -translate-y-1/2 cursor-pointer"
                  style={{
                    left: `${((zone.coordinates.lng - 76.43) / 0.03) * 100}%`,
                    top: `${((11.75 - zone.coordinates.lat) / 0.03) * 100}%`,
                  }}
                  onClick={() => setSelectedZone(selectedZone === zone.id ? null : zone.id)}
                >
                  <div
                    className={`w-8 h-8 rounded-full border-2 border-white shadow-lg ${
                      zone.riskLevel === "Critical"
                        ? "bg-red-500 animate-pulse"
                        : zone.riskLevel === "High"
                          ? "bg-orange-500"
                          : "bg-yellow-500"
                    } flex items-center justify-center`}
                  >
                    <AlertTriangle className="h-4 w-4 text-white" />
                  </div>
                </div>
              ))}

            {/* Map Legend */}
            <div className="absolute bottom-4 left-4 bg-white p-3 rounded-lg shadow-lg border border-green-300">
              <div className="text-xs font-medium text-green-800 mb-2">Live Map Legend</div>
              <div className="space-y-1 text-xs">
                <div className="flex items-center space-x-2">
                  <div className="w-3 h-3 bg-orange-500 rounded-full"></div>
                  <span className="text-green-700">Bengal Tiger</span>
                </div>
                <div className="flex items-center space-x-2">
                  <div className="w-3 h-3 bg-gray-600 rounded-full"></div>
                  <span className="text-green-700">Asian Elephant</span>
                </div>
                <div className="flex items-center space-x-2">
                  <div className="w-3 h-3 bg-yellow-600 rounded-full"></div>
                  <span className="text-green-700">Indian Leopard</span>
                </div>
                <div className="flex items-center space-x-2">
                  <AlertTriangle className="h-3 w-3 text-red-500" />
                  <span className="text-green-700">Conflict Zone</span>
                </div>
              </div>
            </div>

            {/* Coordinates Display */}
            <div className="absolute top-4 right-4 bg-white p-2 rounded shadow border border-green-300">
              <div className="text-xs font-medium text-green-800">Current View</div>
              <div className="text-xs text-green-700">11.7401°N, 76.4419°E</div>
              <div className="text-xs text-green-600">Zoom: 1:50,000</div>
            </div>
          </div>

          {/* Selected Zone Details */}
          {selectedZone && (
            <div className="mt-4">
              {realTimeAnimals.find((a) => a.id === selectedZone) && (
                <Card className="border-green-200 bg-green-50">
                  <CardHeader>
                    <CardTitle className="text-green-800">
                      {realTimeAnimals.find((a) => a.id === selectedZone)?.species} - Live Tracking
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    {(() => {
                      const animal = realTimeAnimals.find((a) => a.id === selectedZone)!
                      return (
                        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                          <div>
                            <h4 className="font-medium text-green-800 mb-2">Current Status</h4>
                            <div className="space-y-1 text-sm text-green-700">
                              <div>Name: {animal.name}</div>
                              <div>
                                Status: <Badge className="bg-green-600 text-white">{animal.status}</Badge>
                              </div>
                              <div>
                                Risk Level:{" "}
                                <Badge className={`${getRiskLevelColor(animal.riskLevel)} text-white`}>
                                  {animal.riskLevel}
                                </Badge>
                              </div>
                              <div>Last Seen: {animal.lastSeen.toLocaleTimeString()}</div>
                            </div>
                          </div>
                          <div>
                            <h4 className="font-medium text-green-800 mb-2">GPS Tracking</h4>
                            <div className="space-y-1 text-sm text-green-700">
                              <div>
                                Coordinates: {animal.coordinates.lat.toFixed(4)}°N, {animal.coordinates.lng.toFixed(4)}
                                °E
                              </div>
                              <div>Collar ID: {animal.collarId}</div>
                              <div>Speed: {animal.speed}</div>
                              <div>Direction: {animal.direction}</div>
                            </div>
                          </div>
                          <div>
                            <h4 className="font-medium text-green-800 mb-2">Territory Info</h4>
                            <div className="space-y-1 text-sm text-green-700">
                              <div>Territory: {animal.territory}</div>
                              <div>Distance to Highway: {(Math.random() * 2 + 0.5).toFixed(1)} km</div>
                              <div>Movement Pattern: Normal</div>
                              <div>Battery: 87%</div>
                            </div>
                          </div>
                        </div>
                      )
                    })()}
                  </CardContent>
                </Card>
              )}

              {conflictZones.find((z) => z.id === selectedZone) && (
                <Card className="border-red-200 bg-red-50">
                  <CardHeader>
                    <CardTitle className="text-red-800">Conflict Zone Details</CardTitle>
                  </CardHeader>
                  <CardContent>
                    {(() => {
                      const zone = conflictZones.find((z) => z.id === selectedZone)!
                      return (
                        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                          <div>
                            <h4 className="font-medium text-red-800 mb-2">Zone Information</h4>
                            <div className="space-y-1 text-sm text-red-700">
                              <div>Name: {zone.name}</div>
                              <div>Type: {zone.type}</div>
                              <div>
                                Risk Level:{" "}
                                <Badge className={`${getRiskLevelColor(zone.riskLevel)} text-white`}>
                                  {zone.riskLevel}
                                </Badge>
                              </div>
                              <div>
                                Coordinates: {zone.coordinates.lat.toFixed(4)}°N, {zone.coordinates.lng.toFixed(4)}°E
                              </div>
                            </div>
                          </div>
                          <div>
                            <h4 className="font-medium text-red-800 mb-2">Incident History</h4>
                            <div className="space-y-1 text-sm text-red-700">
                              <div>Total Incidents: {zone.incidents}</div>
                              <div>Last Incident: {zone.lastIncident}</div>
                              <div>Severity Trend: Decreasing</div>
                              <div>Peak Hours: 6-8 PM</div>
                            </div>
                          </div>
                          <div>
                            <h4 className="font-medium text-red-800 mb-2">Mitigation Measures</h4>
                            <div className="space-y-1 text-sm text-red-700">
                              <div>{zone.mitigation}</div>
                              <div>Status: Active</div>
                              <div>Effectiveness: 78%</div>
                              <div>Next Review: 2 weeks</div>
                            </div>
                          </div>
                        </div>
                      )
                    })()}
                  </CardContent>
                </Card>
              )}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Live Animal Tracking Panel */}
      <Card className="border-green-200">
        <CardHeader>
          <CardTitle className="text-green-800">Real-time Animal Tracking Dashboard</CardTitle>
          <CardDescription className="text-green-600">
            Live GPS positions updated every 10 seconds via satellite collars
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {realTimeAnimals.map((animal) => (
              <div key={animal.id} className="border border-green-200 rounded-lg p-4 bg-green-50">
                <div className="flex items-center justify-between mb-3">
                  <div className="flex items-center space-x-3">
                    <div
                      className={`w-4 h-4 rounded-full ${
                        animal.species === "Bengal Tiger"
                          ? "bg-orange-500"
                          : animal.species === "Asian Elephant"
                            ? "bg-gray-600"
                            : "bg-yellow-600"
                      }`}
                    ></div>
                    <div>
                      <div className="font-medium text-green-800">{animal.name}</div>
                      <div className="text-sm text-green-600">
                        {animal.species} • {animal.collarId}
                      </div>
                    </div>
                  </div>
                  <div className="flex items-center space-x-2">
                    <Badge className={`${getRiskLevelColor(animal.riskLevel)} text-white`}>
                      {animal.riskLevel} Risk
                    </Badge>
                    <Badge variant="outline" className="bg-green-100 text-green-800">
                      {animal.status}
                    </Badge>
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-4 gap-4 text-sm">
                  <div>
                    <div className="text-green-700 font-medium">GPS Position</div>
                    <div className="text-green-800">{animal.coordinates.lat.toFixed(4)}°N</div>
                    <div className="text-green-800">{animal.coordinates.lng.toFixed(4)}°E</div>
                  </div>
                  <div>
                    <div className="text-green-700 font-medium">Movement</div>
                    <div className="text-green-800">Speed: {animal.speed}</div>
                    <div className="text-green-800">Direction: {animal.direction}</div>
                  </div>
                  <div>
                    <div className="text-green-700 font-medium">Territory</div>
                    <div className="text-green-800">{animal.territory}</div>
                    <div className="text-green-600">Last Update: {animal.lastSeen.toLocaleTimeString()}</div>
                  </div>
                  <div>
                    <div className="text-green-700 font-medium">Distance to Highway</div>
                    <div className="text-green-800 text-lg font-bold">{(Math.random() * 2 + 0.5).toFixed(1)} km</div>
                    <div className="text-green-600">Safe Distance: &gt;1km</div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

function AlertManagementTab() {
  const [alertFilter, setAlertFilter] = useState("all")
  const [alertHistory, setAlertHistory] = useState<any[]>([])
  const [alertStats, setAlertStats] = useState({
    total_alerts: 0,
    active_alerts: 0,
    resolved_alerts: 0,
    critical_alerts: 0,
    alerts_today: 0,
    avg_response_time: "N/A"
  })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const { toast } = useToast()

  // Fetch alerts from API
  const fetchAlerts = async (status = "all") => {
    try {
      setLoading(true)
      const response = await fetch(`/api/alerts?status=${status}&limit=50`)
      
      if (!response.ok) {
        throw new Error('Failed to fetch alerts')
      }
      
      const data = await response.json()
      setAlertHistory(data.alerts || [])
    } catch (err: any) {
      setError(err.message)
      console.error('Error fetching alerts:', err)
    } finally {
      setLoading(false)
    }
  }

  // Fetch alert statistics
  const fetchAlertStats = async () => {
    try {
      const response = await fetch('/api/alerts/stats')
      
      if (!response.ok) {
        throw new Error('Failed to fetch alert stats')
      }
      
      const data = await response.json()
      setAlertStats(data)
    } catch (err: any) {
      console.error('Error fetching alert stats:', err)
    }
  }

  // Update alert status
  const updateAlertStatus = async (alertId: string, status: string, responseTime?: string) => {
    try {
      const response = await fetch(`/api/alerts/${alertId}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          status,
          response_time: responseTime,
          actions: status === 'Resolved' ? ['Resolved by user'] : []
        }),
      })

      if (!response.ok) {
        throw new Error('Failed to update alert')
      }

      toast({
        title: "Alert Updated",
        description: `Alert has been marked as ${status.toLowerCase()}.`,
        variant: "default"
      })

      // Refresh alerts and stats
      fetchAlerts(alertFilter)
      fetchAlertStats()
    } catch (err: any) {
      toast({
        title: "Error",
        description: err.message,
        variant: "destructive"
      })
    }
  }

  // Load data on component mount and when filter changes
  useEffect(() => {
    fetchAlerts(alertFilter)
    fetchAlertStats()
  }, [alertFilter])

  // Auto-refresh every 30 seconds
  useEffect(() => {
    const interval = setInterval(() => {
      fetchAlerts(alertFilter)
      fetchAlertStats()
    }, 30000)

    return () => clearInterval(interval)
  }, [alertFilter])

  const getStatusColor = (status: string) => {
    switch (status) {
      case "Active":
        return "bg-destructive text-destructive-foreground"
      case "Resolved":
        return "bg-chart-4 text-white"
      case "Pending":
        return "bg-secondary text-secondary-foreground"
      default:
        return "bg-muted text-muted-foreground"
    }
  }

  const getRiskLevelColor = (level: string) => {
    switch (level) {
      case "Critical":
        return "bg-destructive text-destructive-foreground"
      case "High":
        return "bg-secondary text-secondary-foreground"
      case "Medium":
        return "bg-chart-2 text-white"
      case "Low":
        return "bg-chart-4 text-white"
      default:
        return "bg-muted text-muted-foreground"
    }
  }

  const filteredAlerts = alertHistory.filter((alert) => {
    if (alertFilter === "all") return true
    if (alertFilter === "active") return alert.status === "Active"
    if (alertFilter === "resolved") return alert.status === "Resolved"
    if (alertFilter === "critical") return alert.risk_level === "Critical"
    return true
  })

  if (error) {
    return (
      <div className="space-y-6">
        <div>
          <h2 className="text-2xl font-bold text-foreground mb-2">Alert Management System</h2>
          <p className="text-muted-foreground">
            Real-time wildlife alerts and notification management
          </p>
        </div>
        <Card>
          <CardContent className="p-6 text-center">
            <div className="text-destructive mb-2">⚠️ Error Loading Alerts</div>
            <div className="text-muted-foreground">{error}</div>
            <Button 
              onClick={() => {
                setError(null)
                fetchAlerts(alertFilter)
                fetchAlertStats()
              }}
              className="mt-4"
            >
              Retry
            </Button>
          </CardContent>
        </Card>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-foreground mb-2">Advanced Alert Management System</h2>
        <p className="text-muted-foreground">
          Real-time wildlife alerts, emergency protocols, and notification management
        </p>
      </div>

      {/* Alert Statistics */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <Card>
          <CardContent className="p-4 text-center">
            <div className="text-2xl font-bold text-destructive">
              {alertStats.active_alerts}
            </div>
            <div className="text-sm text-muted-foreground">Active Alerts</div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4 text-center">
            <div className="text-2xl font-bold text-primary">{alertStats.alerts_today}</div>
            <div className="text-sm text-muted-foreground">Alerts Today</div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4 text-center">
            <div className="text-2xl font-bold text-chart-4">
              {alertStats.resolved_alerts}
            </div>
            <div className="text-sm text-muted-foreground">Resolved</div>
          </CardContent>
        </Card>
        <Card>
          <CardContent className="p-4 text-center">
            <div className="text-2xl font-bold text-secondary">{alertStats.avg_response_time}</div>
            <div className="text-sm text-muted-foreground">Avg Response</div>
          </CardContent>
        </Card>
      </div>

      {/* Alert Filters */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center justify-between">
            <span>Alert History & Management</span>
            <div className="flex items-center space-x-2">
              <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
              <span className="text-sm text-muted-foreground">Live Updates</span>
            </div>
          </CardTitle>
        </CardHeader>
        <CardContent>
          <div className="flex space-x-2 mb-4">
            <Button
              variant={alertFilter === "all" ? "default" : "outline"}
              size="sm"
              onClick={() => setAlertFilter("all")}
            >
              All Alerts ({alertStats.total_alerts})
            </Button>
            <Button
              variant={alertFilter === "active" ? "default" : "outline"}
              size="sm"
              onClick={() => setAlertFilter("active")}
            >
              Active ({alertStats.active_alerts})
            </Button>
            <Button
              variant={alertFilter === "resolved" ? "default" : "outline"}
              size="sm"
              onClick={() => setAlertFilter("resolved")}
            >
              Resolved ({alertStats.resolved_alerts})
            </Button>
            <Button
              variant={alertFilter === "critical" ? "default" : "outline"}
              size="sm"
              onClick={() => setAlertFilter("critical")}
            >
              Critical ({alertStats.critical_alerts})
            </Button>
          </div>

          {loading ? (
            <div className="text-center py-8">
              <div className="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-primary"></div>
              <div className="text-muted-foreground mt-2">Loading alerts...</div>
            </div>
          ) : filteredAlerts.length === 0 ? (
            <div className="text-center py-8 text-muted-foreground">
              <Bell className="h-12 w-12 mx-auto mb-4 opacity-50" />
              <div>No alerts found for the selected filter</div>
            </div>
          ) : (
            <div className="space-y-4">
              {filteredAlerts.map((alert) => (
                <div key={alert.id} className="border border-border rounded-lg p-4">
                  <div className="flex items-start justify-between mb-3">
                    <div>
                      <div className="font-medium text-foreground">{alert.animal}</div>
                      <div className="text-sm text-muted-foreground">{alert.location}</div>
                      <div className="text-xs text-muted-foreground">
                        {new Date(alert.created_at).toLocaleString()}
                      </div>
                    </div>
                    <div className="flex space-x-2">
                      <Badge className={getRiskLevelColor(alert.risk_level)}>{alert.risk_level}</Badge>
                      <Badge className={getStatusColor(alert.status)}>{alert.status}</Badge>
                    </div>
                  </div>

                  <div className="text-sm text-muted-foreground mb-3">{alert.description}</div>

                  <div className="space-y-2">
                    {alert.response_time && (
                      <div className="text-sm">
                        <strong>Response Time:</strong> {alert.response_time}
                      </div>
                    )}
                    {alert.actions && alert.actions.length > 0 && (
                      <div className="text-sm">
                        <strong>Actions Taken:</strong>
                        <ul className="list-disc pl-5 mt-1">
                          {alert.actions.map((action: string, index: number) => (
                            <li key={index}>{action}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>

                  {/* Action buttons for active alerts */}
                  {alert.status === 'Active' && (
                    <div className="flex space-x-2 mt-4 pt-3 border-t border-border">
                      <Button
                        size="sm"
                        onClick={() => updateAlertStatus(alert.id, 'Resolved', '5 minutes')}
                        className="bg-chart-4 hover:bg-chart-4/90"
                      >
                        <CheckCircle className="h-4 w-4 mr-1" />
                        Mark Resolved
                      </Button>
                      <Button
                        size="sm"
                        variant="outline"
                        onClick={() => updateAlertStatus(alert.id, 'Pending')}
                      >
                        <Clock className="h-4 w-4 mr-1" />
                        Mark Pending
                      </Button>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Emergency Contacts */}
      <Card>
        <CardHeader>
          <CardTitle>Emergency Contacts & Protocols</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="space-y-3">
              <h4 className="font-semibold">Forest Department</h4>
              <div className="space-y-2 text-sm">
                <div>Range Officer: +91-9876543210</div>
                <div>Deputy Conservator: +91-9876543211</div>
                <div>Emergency Hotline: 1926</div>
              </div>
            </div>
            <div className="space-y-3">
              <h4 className="font-semibold">Emergency Services</h4>
              <div className="space-y-2 text-sm">
                <div>Police Control Room: 100</div>
                <div>Medical Emergency: 108</div>
                <div>Fire Department: 101</div>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  )
}

// Audio Distance Map Component
function AudioDistanceMap({ 
  liveDetections, 
  lastDetection, 
  predictResult 
}: { 
  liveDetections: any[], 
  lastDetection: any, 
  predictResult: any 
}) {
  const [selectedSource, setSelectedSource] = useState<string | null>(null)
  const [mapCenter] = useState({ x: 50, y: 50 }) // Center represents sensor location

  // Convert prediction data to map-ready format - LIMITED TO ONE OBJECT
  const getAudioSources = () => {
    const sources: any[] = []
    
    // Priority 1: Show current prediction result if available
    if (predictResult && predictResult.predicted_class) {
      const confidence = predictResult.confidence_scores[0] || 0
      const confidencePercent = typeof confidence === 'number' ? confidence * 100 : 75
      
      // Calculate distance based on confidence (higher confidence = closer)
      const baseDistance = 100 // minimum distance in meters
      const maxDistance = 500 // maximum distance in meters
      const distance = baseDistance + (maxDistance - baseDistance) * (1 - confidencePercent / 100)
      
      // Generate position based on distance and stable direction
      const angle = (Date.now() * 0.0003) % (2 * Math.PI) // Much slower rotation
      const normalizedDistance = Math.min(distance / 600, 0.4) // Normalize to map scale
      const x = mapCenter.x + normalizedDistance * Math.cos(angle) * 80
      const y = mapCenter.y + normalizedDistance * Math.sin(angle) * 80
      
      sources.push({
        id: 'current-prediction',
        animal: predictResult.predicted_class,
        confidence: confidencePercent,
        distance: Math.round(distance),
        direction: getDirection(angle),
        coordinates: { 
          x: Math.max(10, Math.min(90, x)), 
          y: Math.max(10, Math.min(90, y)) 
        },
        timestamp: new Date(),
        signalStrength: confidencePercent > 80 ? 'Strong' : confidencePercent > 60 ? 'Medium' : 'Weak',
        location: 'Live Prediction',
        isPrediction: true,
        alertCreated: predictResult.alert_created,
        emailSent: predictResult.email_sent
      })
      
      // Return early - only show current prediction
      return sources
    }

    // Priority 2: If no current prediction, show the most recent live detection
    if (liveDetections.length > 0) {
      const mostRecentDetection = liveDetections[0] // Get the first (most recent) detection
      
      if (mostRecentDetection && mostRecentDetection.animal && mostRecentDetection.confidence) {
        const confidencePercent = mostRecentDetection.confidence
        
        // Calculate distance based on confidence
        const baseDistance = 80
        const maxDistance = 450
        const distance = baseDistance + (maxDistance - baseDistance) * (1 - confidencePercent / 100)
        
        // Generate position for the detection - slower movement
        const angle = (Date.now() * 0.0002) % (2 * Math.PI) // Very slow rotation
        const normalizedDistance = Math.min(distance / 600, 0.35)
        const x = mapCenter.x + normalizedDistance * Math.cos(angle) * 75
        const y = mapCenter.y + normalizedDistance * Math.sin(angle) * 75
        
        sources.push({
          id: mostRecentDetection.id || 'most-recent',
          animal: mostRecentDetection.animal,
          confidence: confidencePercent,
          distance: Math.round(distance),
          direction: getDirection(angle),
          coordinates: { 
            x: Math.max(15, Math.min(85, x)), 
            y: Math.max(15, Math.min(85, y)) 
          },
          timestamp: mostRecentDetection.timestamp || new Date(),
          signalStrength: confidencePercent > 80 ? 'Strong' : confidencePercent > 60 ? 'Medium' : 'Weak',
          location: mostRecentDetection.location || 'Recent Detection',
          isPrediction: false,
          alertCreated: mostRecentDetection.alertCreated,
          emailSent: mostRecentDetection.emailSent
        })
      }
    }

    return sources
  }

  // Helper function to get direction from angle
  const getDirection = (angle: number) => {
    const degrees = (angle * 180 / Math.PI + 360) % 360
    if (degrees < 22.5 || degrees >= 337.5) return 'N'
    if (degrees < 67.5) return 'NE'
    if (degrees < 112.5) return 'E'
    if (degrees < 157.5) return 'SE'
    if (degrees < 202.5) return 'S'
    if (degrees < 247.5) return 'SW'
    if (degrees < 292.5) return 'W'
    return 'NW'
  }

  const audioSources = getAudioSources()

  const getConfidenceColor = (confidence: number) => {
    // Always return green regardless of confidence
    return 'bg-green-500'
  }

  const getConfidenceSize = (confidence: number, isPrediction: boolean = false) => {
    if (isPrediction) {
      // Larger sizes for current predictions
      if (confidence >= 90) return 'w-6 h-6'
      if (confidence >= 80) return 'w-5 h-5'
      if (confidence >= 70) return 'w-4 h-4'
      return 'w-3 h-3'
    } else {
      // Standard sizes for historical detections
      if (confidence >= 90) return 'w-4 h-4'
      if (confidence >= 80) return 'w-3.5 h-3.5'
      if (confidence >= 70) return 'w-3 h-3'
      return 'w-2.5 h-2.5'
    }
  }

  const getDistanceFromCenter = (source: any) => {
    const dx = source.coordinates.x - mapCenter.x
    const dy = source.coordinates.y - mapCenter.y
    return Math.sqrt(dx * dx + dy * dy) * 10 // Scale to approximate meters
  }

  // Show empty state if no data
  if (audioSources.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center h-64 text-muted-foreground">
        <Radio className="h-12 w-12 mb-4 opacity-50" />
        <div className="text-lg font-medium mb-2">No Wildlife Detection</div>
        <div className="text-sm text-center">
          Upload an audio file or use the microphone to trigger a prediction.<br />
          The most recent wildlife detection will appear here as a green pin.
        </div>
      </div>
    )
  }

  return (
    <div className="space-y-4">
      {/* Google Maps Style Legend */}
      <div className="bg-white rounded-lg shadow-md border border-gray-200 p-4 mb-4">
        <div className="flex flex-wrap items-center gap-6 text-sm">
          <div className="flex items-center space-x-2">
            <div className="w-6 h-6 bg-blue-500 rounded-full border-2 border-white shadow-md flex items-center justify-center relative">
              <Radio className="w-3 h-3 text-white" />
              <div className="absolute inset-0 bg-blue-400 rounded-full animate-ping opacity-30"></div>
            </div>
            <span className="font-medium text-gray-700">Audio Sensor</span>
          </div>
          <div className="flex items-center space-x-2">
            <div className="relative">
              <div className="w-5 h-5 bg-green-500 rounded-full border-2 border-white shadow-md"></div>
              <div className="absolute w-2 h-2 bg-green-500 transform rotate-45" style={{
                left: '50%',
                top: '100%',
                transform: 'translateX(-50%) translateY(-2px) rotate(45deg)',
                clipPath: 'polygon(0 0, 100% 0, 50% 100%)'
              }}></div>
            </div>
            <span className="text-gray-600">Wildlife Detection</span>
          </div>
          <div className="flex items-center space-x-2">
            <div className="w-3 h-3 bg-blue-500 rounded-full border border-white animate-pulse"></div>
            <span className="text-gray-600">Live Prediction</span>
          </div>
          <div className="flex items-center space-x-2">
            <div className="w-3 h-3 bg-green-500 rounded-full opacity-50"></div>
            <span className="text-gray-600">Historical Detection</span>
          </div>
        </div>
      </div>

      {/* Interactive Map - Google Maps Style */}
      <div className="relative w-full h-80 bg-gray-900 rounded-lg border border-gray-300 overflow-hidden shadow-lg">
        {/* Satellite/Terrain Background */}
        <div 
          className="absolute inset-0 opacity-90"
          style={{
            backgroundImage: `
              radial-gradient(circle at 20% 30%, #2d5016 0%, #1a3009 30%),
              radial-gradient(circle at 80% 70%, #4a7c59 0%, #2d5016 50%),
              radial-gradient(circle at 60% 20%, #1a3009 0%, #0d1a04 40%),
              linear-gradient(45deg, #2d5016 25%, transparent 25%),
              linear-gradient(-45deg, #1a3009 25%, transparent 25%),
              linear-gradient(45deg, transparent 75%, #2d5016 75%),
              linear-gradient(-45deg, transparent 75%, #1a3009 75%)
            `,
            backgroundSize: '40px 40px, 60px 60px, 80px 80px, 20px 20px, 20px 20px, 20px 20px, 20px 20px',
            backgroundPosition: '0 0, 0 0, 0 0, 0 0, 10px 10px, 0 10px, 10px 0'
          }}
        />
        
        {/* Forest/Vegetation Texture Overlay */}
        <div 
          className="absolute inset-0 opacity-30"
          style={{
            backgroundImage: `
              repeating-linear-gradient(
                0deg,
                transparent,
                transparent 2px,
                rgba(45, 80, 22, 0.1) 2px,
                rgba(45, 80, 22, 0.1) 4px
              ),
              repeating-linear-gradient(
                90deg,
                transparent,
                transparent 2px,
                rgba(26, 48, 9, 0.1) 2px,
                rgba(26, 48, 9, 0.1) 4px
              )
            `
          }}
        />

        {/* Roads/Paths */}
        <div className="absolute inset-0">
          {/* Main highway */}
          <div 
            className="absolute bg-gray-700 opacity-80"
            style={{
              width: '4px',
              height: '100%',
              left: '45%',
              top: '0%',
              transform: 'rotate(15deg)',
              transformOrigin: 'center',
              boxShadow: 'inset 0 0 0 1px #555, 0 0 4px rgba(0,0,0,0.3)'
            }}
          />
          
          {/* Secondary road */}
          <div 
            className="absolute bg-gray-600 opacity-60"
            style={{
              width: '2px',
              height: '80%',
              left: '70%',
              top: '10%',
              transform: 'rotate(-25deg)',
              transformOrigin: 'center'
            }}
          />
          
          {/* Trail path */}
          <div 
            className="absolute bg-yellow-700 opacity-40"
            style={{
              width: '1px',
              height: '60%',
              left: '25%',
              top: '20%',
              transform: 'rotate(45deg)',
              transformOrigin: 'center'
            }}
          />
        </div>

        {/* Water features */}
        <div className="absolute inset-0">
          {/* Small river/stream */}
          <div 
            className="absolute opacity-70"
            style={{
              width: '3px',
              height: '70%',
              left: '15%',
              top: '15%',
              background: 'linear-gradient(to bottom, #1e40af, #1e3a8a)',
              transform: 'rotate(10deg)',
              transformOrigin: 'center',
              borderRadius: '2px',
              boxShadow: '0 0 3px rgba(30, 64, 175, 0.5)'
            }}
          />
          
          {/* Small pond */}
          <div 
            className="absolute w-6 h-4 bg-blue-600 opacity-60 rounded-full"
            style={{
              left: '80%',
              top: '30%',
              boxShadow: 'inset 0 0 3px rgba(0,0,0,0.3), 0 0 3px rgba(30, 64, 175, 0.4)'
            }}
          />
        </div>

        {/* Grid lines (subtle) */}
        <div className="absolute inset-0 opacity-10">
          {Array.from({ length: 10 }).map((_, i) => (
            <div key={`v-${i}`} className="absolute top-0 bottom-0 w-px bg-white" style={{ left: `${i * 10}%` }} />
          ))}
          {Array.from({ length: 8 }).map((_, i) => (
            <div key={`h-${i}`} className="absolute left-0 right-0 h-px bg-white" style={{ top: `${i * 12.5}%` }} />
          ))}
        </div>

        {/* Distance rings around center sensor */}
        <div className="absolute inset-0">
          {[100, 200, 300, 400].map(distance => (
            <div
              key={distance}
              className="absolute border-2 border-blue-400 rounded-full opacity-30"
              style={{
                width: `${distance / 5}%`,
                height: `${distance / 5}%`,
                left: `${mapCenter.x - distance / 10}%`,
                top: `${mapCenter.y - distance / 10}%`,
                boxShadow: '0 0 5px rgba(59, 130, 246, 0.5)'
              }}
            />
          ))}
        </div>

        {/* Central sensor location - Enhanced */}
        <div
          className="absolute w-6 h-6 bg-blue-500 rounded-full border-3 border-white shadow-xl z-10 flex items-center justify-center transition-all duration-700 ease-in-out"
          style={{
            left: `${mapCenter.x}%`,
            top: `${mapCenter.y}%`,
            transform: 'translate(-50%, -50%)',
            boxShadow: '0 0 15px rgba(59, 130, 246, 0.8), inset 0 0 5px rgba(255,255,255,0.3)'
          }}
        >
          <Radio className="w-4 h-4 text-white" />
          <div className="absolute inset-0 bg-blue-400 rounded-full opacity-40"
               style={{
                 animation: 'ping 4s cubic-bezier(0, 0, 0.2, 1) infinite'
               }}>
          </div>
        </div>

        {/* Audio source markers - Google Maps Pin Style */}
        {audioSources.map((source) => (
          <div
            key={source.id}
            className="absolute z-20 cursor-pointer hover:scale-110 transition-all duration-700 ease-in-out"
            style={{
              left: `${source.coordinates.x}%`,
              top: `${source.coordinates.y}%`,
              transform: 'translate(-50%, -100%)'
            }}
            onClick={() => setSelectedSource(selectedSource === source.id ? null : source.id)}
            title={`${source.animal} - ${source.confidence.toFixed(1)}% confidence${source.isPrediction ? ' (Current Prediction)' : ''}`}
          >
            {/* Pin Shadow */}
            <div 
              className="absolute bg-black opacity-20 rounded-full transition-all duration-700 ease-in-out"
              style={{
                width: source.isPrediction ? '20px' : '16px',
                height: source.isPrediction ? '10px' : '8px',
                left: '50%',
                top: source.isPrediction ? '32px' : '28px',
                transform: 'translateX(-50%)',
                filter: 'blur(2px)'
              }}
            />
            
            {/* Main Pin */}
            <div 
              className={`relative ${getConfidenceColor(source.confidence).replace('bg-', 'bg-')} rounded-full border-2 border-white shadow-lg transition-all duration-700 ease-in-out`}
              style={{
                width: source.isPrediction ? '24px' : '20px',
                height: source.isPrediction ? '24px' : '20px',
                boxShadow: '0 4px 8px rgba(0,0,0,0.3), 0 0 0 1px rgba(255,255,255,0.8)'
              }}
            >
              {/* Pin Point */}
              <div 
                className={`absolute ${getConfidenceColor(source.confidence)} transform rotate-45 transition-all duration-700 ease-in-out`}
                style={{
                  width: '8px',
                  height: '8px',
                  left: '50%',
                  top: '100%',
                  transform: 'translateX(-50%) translateY(-4px) rotate(45deg)',
                  clipPath: 'polygon(0 0, 100% 0, 50% 100%)'
                }}
              />
              
              {/* Animal Icon/Indicator */}
              <div className="absolute inset-0 flex items-center justify-center transition-all duration-700 ease-in-out">
                <div className="w-3 h-3 bg-white rounded-full flex items-center justify-center">
                  <div className={`w-2 h-2 ${getConfidenceColor(source.confidence)} rounded-full`}></div>
                </div>
              </div>
              
              {/* Pulse animation for recent detections or current predictions - SLOWER */}
              {(Date.now() - source.timestamp.getTime() < 300000 || source.isPrediction) && (
                <div className={`absolute inset-0 ${getConfidenceColor(source.confidence)} rounded-full opacity-50`}
                     style={{
                       animation: 'ping 3s cubic-bezier(0, 0, 0.2, 1) infinite'
                     }}>
                </div>
              )}
              
              {/* Special indicator for current prediction - SLOWER */}
              {source.isPrediction && (
                <div className="absolute -top-1 -right-1 w-3 h-3 bg-blue-500 rounded-full border border-white flex items-center justify-center transition-all duration-700 ease-in-out">
                  <div className="w-1.5 h-1.5 bg-white rounded-full" 
                       style={{
                         animation: 'pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite'
                       }}>
                  </div>
                </div>
              )}
            </div>
            
            {/* Info Label */}
            <div className="absolute top-full left-1/2 transform -translate-x-1/2 mt-1 bg-black bg-opacity-75 text-white text-xs px-2 py-1 rounded whitespace-nowrap opacity-0 hover:opacity-100 transition-opacity duration-500 ease-in-out pointer-events-none">
              {source.animal}<br />
              {source.confidence.toFixed(1)}% • {source.distance}m
            </div>
          </div>
        ))}

        {/* Google Maps Style Controls */}
        <div className="absolute top-4 right-4 flex flex-col space-y-2 z-30">
          {/* Zoom Controls */}
          <div className="bg-white rounded-md shadow-lg border border-gray-300 overflow-hidden">
            <button className="w-8 h-8 flex items-center justify-center hover:bg-gray-100 transition-colors border-b border-gray-200">
              <span className="text-lg font-bold text-gray-600">+</span>
            </button>
            <button className="w-8 h-8 flex items-center justify-center hover:bg-gray-100 transition-colors">
              <span className="text-lg font-bold text-gray-600">−</span>
            </button>
          </div>
          
          {/* Compass */}
          <div className="w-10 h-10 bg-white rounded-full shadow-lg border border-gray-300 flex items-center justify-center relative">
            <div className="w-8 h-8 relative">
              <div className="absolute inset-0 flex items-center justify-center">
                <div className="w-6 h-6 relative">
                  <div className="absolute top-0 left-1/2 transform -translate-x-1/2 w-0 h-0 border-l-2 border-r-2 border-b-3 border-transparent border-b-red-500"></div>
                  <div className="absolute bottom-0 left-1/2 transform -translate-x-1/2 w-0 h-0 border-l-2 border-r-2 border-t-3 border-transparent border-t-gray-400"></div>
                </div>
              </div>
              <div className="absolute -top-1 left-1/2 transform -translate-x-1/2 text-xs font-bold text-red-600">N</div>
            </div>
          </div>
          
          {/* Layer Toggle */}
          <div className="bg-white rounded-md shadow-lg border border-gray-300 p-1">
            <button className="w-8 h-8 flex items-center justify-center hover:bg-gray-100 transition-colors rounded">
              <div className="w-4 h-4 bg-green-500 rounded-sm"></div>
            </button>
          </div>
        </div>

        {/* Google Maps Style Scale */}
        <div className="absolute bottom-4 left-4 bg-white px-3 py-2 rounded-md shadow-lg border border-gray-300 text-xs font-medium text-gray-700">
          <div className="flex items-center space-x-3">
            <div className="flex items-center space-x-1">
              <div className="w-12 h-0.5 bg-black"></div>
              <span>100 m</span>
            </div>
            <div className="text-gray-400">|</div>
            <div className="text-gray-500">1:5000</div>
          </div>
        </div>

        {/* Satellite/Map Type Indicator */}
        <div className="absolute bottom-4 right-4 bg-white px-2 py-1 rounded-md shadow-lg border border-gray-300 text-xs text-gray-600">
          Satellite
        </div>
      </div>

      {/* Selected source details */}
      {selectedSource && (() => {
        const source = audioSources.find(s => s.id === selectedSource)
        return source && (
          <Card className={`mt-4 border-l-4 ${source.isPrediction ? 'border-l-blue-500 bg-blue-50/50' : 'border-l-primary'}`}>
            <CardContent className="pt-4">
              <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <div>
                  <div className="text-sm font-medium text-muted-foreground">Animal</div>
                  <div className="font-semibold flex items-center space-x-2">
                    <span>{source.animal}</span>
                    {source.isPrediction && (
                      <Badge variant="outline" className="bg-blue-100 text-blue-800 text-xs">
                        Current Prediction
                      </Badge>
                    )}
                  </div>
                </div>
                <div>
                  <div className="text-sm font-medium text-muted-foreground">Confidence</div>
                  <div className="flex items-center space-x-2">
                    <div className={`w-3 h-3 ${getConfidenceColor(source.confidence)} rounded-full`}></div>
                    <span className="font-semibold">{source.confidence.toFixed(1)}%</span>
                  </div>
                </div>
                <div>
                  <div className="text-sm font-medium text-muted-foreground">Estimated Distance</div>
                  <div className="font-semibold">{source.distance}m {source.direction}</div>
                  <div className="text-xs text-muted-foreground">
                    {source.distance < 150 ? 'Very Close' : source.distance < 300 ? 'Close' : 'Distant'}
                  </div>
                </div>
                <div>
                  <div className="text-sm font-medium text-muted-foreground">Signal Strength</div>
                  <div className="font-semibold">{source.signalStrength}</div>
                </div>
                <div>
                  <div className="text-sm font-medium text-muted-foreground">Source</div>
                  <div className="font-semibold">{source.location}</div>
                </div>
                <div>
                  <div className="text-sm font-medium text-muted-foreground">Detection Time</div>
                  <div className="font-semibold">
                    {source.isPrediction ? 'Just now' : `${Math.floor((Date.now() - source.timestamp.getTime()) / 60000)}m ago`}
                  </div>
                </div>
                <div>
                  <div className="text-sm font-medium text-muted-foreground">Status</div>
                  <Badge variant="outline" className={`${source.isPrediction || Date.now() - source.timestamp.getTime() < 300000 ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'}`}>
                    {source.isPrediction ? 'Live Prediction' : Date.now() - source.timestamp.getTime() < 300000 ? 'Recent' : 'Historical'}
                  </Badge>
                </div>
                <div>
                  <div className="text-sm font-medium text-muted-foreground">Distance Formula</div>
                  <div className="font-semibold text-xs">
                    Base: 100m + (400m × {((100-source.confidence)/100).toFixed(2)})
                  </div>
                </div>
              </div>
              
              {/* Prediction-specific information */}
              {source.isPrediction && (
                <div className="mt-4 p-3 bg-blue-50 rounded-lg border border-blue-200">
                  <div className="flex items-center space-x-2 mb-2">
                    <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
                    <span className="text-sm font-medium text-blue-900">Prediction Results</span>
                  </div>
                  <div className="grid grid-cols-2 gap-4 text-xs">
                    <div className="flex items-center space-x-2">
                      <div className={`w-2 h-2 rounded-full ${source.alertCreated ? 'bg-green-500' : 'bg-gray-300'}`}></div>
                      <span>Alert {source.alertCreated ? 'Created' : 'Not Created'}</span>
                    </div>
                    <div className="flex items-center space-x-2">
                      <div className={`w-2 h-2 rounded-full ${source.emailSent ? 'bg-blue-500' : 'bg-gray-300'}`}></div>
                      <span>Email {source.emailSent ? 'Sent' : 'Not Sent'}</span>
                    </div>
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        )
      })()}

      {/* Audio Sources List */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
        {audioSources.map((source) => (
          <div 
            key={source.id}
            className={`p-3 rounded-lg border transition-all cursor-pointer ${
              selectedSource === source.id 
                ? 'border-primary bg-primary/5' 
                : 'border-border hover:border-primary/50'
            }`}
            onClick={() => setSelectedSource(selectedSource === source.id ? null : source.id)}
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center space-x-3">
                <div className={`w-3 h-3 ${getConfidenceColor(source.confidence)} rounded-full`}></div>
                <div>
                  <div className="font-medium text-sm">{source.animal}</div>
                  <div className="text-xs text-muted-foreground">
                    {source.distance}m {source.direction} • {source.confidence.toFixed(1)}%
                  </div>
                </div>
              </div>
              <div className="text-xs text-muted-foreground">
                {Math.floor((Date.now() - source.timestamp.getTime()) / 60000)}m ago
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
