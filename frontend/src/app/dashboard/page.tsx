"use client";

import React, { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { 
  Brain, 
  User, 
  Building, 
  Briefcase, 
  Target, 
  TrendingUp, 
  Clock, 
  Users,
  FileText,
  Calendar,
  BarChart3,
  Settings,
  LogOut,
  Plus,
  Search,
  Filter
} from "lucide-react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";

export default function DashboardPage() {
  const [userType, setUserType] = useState<"candidate" | "employer">("candidate");
  const [isLoading, setIsLoading] = useState(true);
  const router = useRouter();
  const searchParams = useSearchParams();

  useEffect(() => {
    // Get user type from URL params or mock data
    const type = searchParams.get("type") as "candidate" | "employer" || "candidate";
    setUserType(type);
    setIsLoading(false);
  }, [searchParams]);

  const handleLogout = () => {
    // TODO: Implement actual logout
    router.push("/");
  };

  if (isLoading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <Brain className="h-8 w-8 text-blue-600 animate-spin mx-auto mb-4" />
          <p className="text-gray-600">Loading dashboard...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b">
        <div className="container mx-auto px-4 py-4 flex justify-between items-center">
          <div className="flex items-center space-x-2">
            <Brain className="h-8 w-8 text-blue-600" />
            <span className="text-2xl font-bold text-gray-900">TalentFlow AI</span>
          </div>
          <div className="flex items-center space-x-4">
            <Badge variant="secondary">
              {userType === "candidate" ? (
                <>
                  <User className="h-4 w-4 mr-1" />
                  Candidate
                </>
              ) : (
                <>
                  <Building className="h-4 w-4 mr-1" />
                  Employer
                </>
              )}
            </Badge>
            <Button variant="ghost" onClick={handleLogout}>
              <LogOut className="h-4 w-4 mr-2" />
              Logout
            </Button>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-4 py-8">
        {/* Welcome Section */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 mb-2">
            Welcome back, {userType === "candidate" ? "John" : "Sarah"}!
          </h1>
          <p className="text-gray-600">
            {userType === "candidate" 
              ? "Discover your next career opportunity with AI-powered job matching."
              : "Find the perfect candidates for your open positions."
            }
          </p>
        </div>

        {/* Stats Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">
                {userType === "candidate" ? "Applications" : "Open Jobs"}
              </CardTitle>
              <Briefcase className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{userType === "candidate" ? "12" : "8"}</div>
              <p className="text-xs text-muted-foreground">
                {userType === "candidate" ? "+2 from last week" : "+1 from last week"}
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">
                {userType === "candidate" ? "Interviews" : "Candidates"}
              </CardTitle>
              <Users className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{userType === "candidate" ? "5" : "24"}</div>
              <p className="text-xs text-muted-foreground">
                {userType === "candidate" ? "3 scheduled" : "12 new this week"}
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Match Score</CardTitle>
              <Target className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">87%</div>
              <p className="text-xs text-muted-foreground">
                {userType === "candidate" ? "Above average" : "High quality matches"}
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">AI Insights</CardTitle>
              <Brain className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">15</div>
              <p className="text-xs text-muted-foreground">
                Recommendations generated
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Main Content */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Left Column */}
          <div className="lg:col-span-2 space-y-6">
            {/* Quick Actions */}
            <Card>
              <CardHeader>
                <CardTitle>Quick Actions</CardTitle>
                <CardDescription>
                  {userType === "candidate" 
                    ? "Manage your job search and profile"
                    : "Post jobs and manage candidates"
                  }
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 gap-4">
                  {userType === "candidate" ? (
                    <>
                      <Button className="h-20 flex flex-col items-center justify-center space-y-2">
                        <FileText className="h-6 w-6" />
                        <span>Build Resume</span>
                      </Button>
                      <Button variant="outline" className="h-20 flex flex-col items-center justify-center space-y-2">
                        <Search className="h-6 w-6" />
                        <span>Find Jobs</span>
                      </Button>
                      <Button variant="outline" className="h-20 flex flex-col items-center justify-center space-y-2">
                        <Calendar className="h-6 w-6" />
                        <span>AI Scheduling</span>
                      </Button>
                      <Button variant="outline" className="h-20 flex flex-col items-center justify-center space-y-2">
                        <BarChart3 className="h-6 w-6" />
                        <span>Analytics</span>
                      </Button>
                    </>
                  ) : (
                    <>
                      <Button className="h-20 flex flex-col items-center justify-center space-y-2">
                        <Plus className="h-6 w-6" />
                        <span>Post Job</span>
                      </Button>
                      <Button variant="outline" className="h-20 flex flex-col items-center justify-center space-y-2">
                        <Users className="h-6 w-6" />
                        <span>View Candidates</span>
                      </Button>
                      <Link href="/scheduling">
                        <Button variant="outline" className="h-20 flex flex-col items-center justify-center space-y-2 w-full">
                          <Calendar className="h-6 w-6" />
                          <span>AI Scheduling</span>
                        </Button>
                      </Link>
                      <Button variant="outline" className="h-20 flex flex-col items-center justify-center space-y-2">
                        <BarChart3 className="h-6 w-6" />
                        <span>Analytics</span>
                      </Button>
                    </>
                  )}
                </div>
              </CardContent>
            </Card>

            {/* Recent Activity */}
            <Card>
              <CardHeader>
                <CardTitle>Recent Activity</CardTitle>
                <CardDescription>
                  Your latest updates and notifications
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="flex items-center space-x-3">
                    <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                    <div className="flex-1">
                      <p className="text-sm font-medium">
                        {userType === "candidate" 
                          ? "New job match found: Senior Python Developer at TechCorp"
                          : "New application received for Senior Python Developer position"
                        }
                      </p>
                      <p className="text-xs text-gray-500">2 hours ago</p>
                    </div>
                    <Badge variant="secondary">Match: 92%</Badge>
                  </div>
                  
                  <div className="flex items-center space-x-3">
                    <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
                    <div className="flex-1">
                      <p className="text-sm font-medium">
                        {userType === "candidate" 
                          ? "Interview scheduled for tomorrow at 2:00 PM"
                          : "Interview scheduled with John Doe for tomorrow at 2:00 PM"
                        }
                      </p>
                      <p className="text-xs text-gray-500">4 hours ago</p>
                    </div>
                    <Badge variant="outline">Scheduled</Badge>
                  </div>
                  
                  <div className="flex items-center space-x-3">
                    <div className="w-2 h-2 bg-yellow-500 rounded-full"></div>
                    <div className="flex-1">
                      <p className="text-sm font-medium">
                        {userType === "candidate" 
                          ? "Resume analysis complete - 3 optimization suggestions"
                          : "AI analysis complete for 5 new applications"
                        }
                      </p>
                      <p className="text-xs text-gray-500">1 day ago</p>
                    </div>
                    <Badge variant="secondary">AI Insights</Badge>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Right Column */}
          <div className="space-y-6">
            {/* AI Recommendations */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <Brain className="h-5 w-5 mr-2 text-blue-600" />
                  AI Recommendations
                </CardTitle>
                <CardDescription>
                  Personalized suggestions powered by AI
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  <div className="p-3 bg-blue-50 rounded-lg">
                    <p className="text-sm font-medium text-blue-900">
                      {userType === "candidate" 
                        ? "Improve your Python skills"
                        : "Consider remote candidates"
                      }
                    </p>
                    <p className="text-xs text-blue-700 mt-1">
                      {userType === "candidate" 
                        ? "Based on your job applications, Python expertise is highly valued."
                        : "Remote candidates show 15% higher retention rates."
                      }
                    </p>
                  </div>
                  
                  <div className="p-3 bg-green-50 rounded-lg">
                    <p className="text-sm font-medium text-green-900">
                      {userType === "candidate" 
                        ? "Update your LinkedIn profile"
                        : "Post more technical roles"
                      }
                    </p>
                    <p className="text-xs text-green-700 mt-1">
                      {userType === "candidate" 
                        ? "LinkedIn profiles increase application success by 40%."
                        : "Technical roles receive 3x more qualified applications."
                      }
                    </p>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Upcoming Events */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <Clock className="h-5 w-5 mr-2 text-purple-600" />
                  Upcoming Events
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  <div className="flex items-center space-x-3">
                    <div className="w-8 h-8 bg-blue-100 rounded-full flex items-center justify-center">
                      <Calendar className="h-4 w-4 text-blue-600" />
                    </div>
                    <div className="flex-1">
                      <p className="text-sm font-medium">Interview with TechCorp</p>
                      <p className="text-xs text-gray-500">Tomorrow, 2:00 PM</p>
                    </div>
                  </div>
                  
                  <div className="flex items-center space-x-3">
                    <div className="w-8 h-8 bg-green-100 rounded-full flex items-center justify-center">
                      <FileText className="h-4 w-4 text-green-600" />
                    </div>
                    <div className="flex-1">
                      <p className="text-sm font-medium">Resume Review</p>
                      <p className="text-xs text-gray-500">Friday, 10:00 AM</p>
                    </div>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Settings */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <Settings className="h-5 w-5 mr-2 text-gray-600" />
                  Quick Settings
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-2">
                  <Button variant="outline" size="sm" className="w-full justify-start">
                    <User className="h-4 w-4 mr-2" />
                    Profile Settings
                  </Button>
                  <Button variant="outline" size="sm" className="w-full justify-start">
                    <Filter className="h-4 w-4 mr-2" />
                    Preferences
                  </Button>
                  <Button variant="outline" size="sm" className="w-full justify-start">
                    <BarChart3 className="h-4 w-4 mr-2" />
                    Analytics
                  </Button>
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </div>
  );
}
