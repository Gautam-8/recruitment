"use client";

import React from "react";
import AutonomousSchedulingInterface from "@/components/scheduling/AutonomousSchedulingInterface";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { 
  Brain, 
  Calendar, 
  Clock, 
  Users, 
  Zap,
  CheckCircle,
  ArrowLeft
} from "lucide-react";
import Link from "next/link";

export default function SchedulingPage() {
  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b">
        <div className="container mx-auto px-4 py-4 flex justify-between items-center">
          <div className="flex items-center space-x-4">
            <Link href="/dashboard">
              <Button variant="ghost" size="sm">
                <ArrowLeft className="h-4 w-4 mr-2" />
                Back to Dashboard
              </Button>
            </Link>
            <div className="flex items-center space-x-2">
              <Brain className="h-6 w-6 text-blue-600" />
              <span className="text-xl font-bold text-gray-900">TalentFlow AI</span>
            </div>
          </div>
          <div className="flex items-center space-x-2">
            <span className="text-sm text-gray-600">Autonomous Scheduling</span>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-4 py-8">
        {/* Hero Section */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center space-x-2 bg-blue-100 text-blue-800 px-4 py-2 rounded-full text-sm font-medium mb-4">
            <Zap className="h-4 w-4" />
            <span>AI-Powered Scheduling</span>
          </div>
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            Autonomous Interview Scheduling
          </h1>
          <p className="text-xl text-gray-600 max-w-3xl mx-auto">
            Let AI automatically find the best time slots for interviews by analyzing 
            both parties' calendars and preferences. Reduce scheduling conflicts by 75%.
          </p>
        </div>

        {/* Features Overview */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <Card>
            <CardHeader>
              <div className="flex items-center space-x-3">
                <div className="p-2 bg-blue-100 rounded-lg">
                  <Calendar className="h-6 w-6 text-blue-600" />
                </div>
                <CardTitle className="text-lg">Calendar Integration</CardTitle>
              </div>
            </CardHeader>
            <CardContent>
              <CardDescription>
                Seamlessly integrates with Google Calendar, Outlook, and Calendly to 
                automatically detect availability and prevent double-booking.
              </CardDescription>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <div className="flex items-center space-x-3">
                <div className="p-2 bg-green-100 rounded-lg">
                  <Brain className="h-6 w-6 text-green-600" />
                </div>
                <CardTitle className="text-lg">AI Optimization</CardTitle>
              </div>
            </CardHeader>
            <CardContent>
              <CardDescription>
                Uses advanced AI algorithms to find optimal time slots based on 
                meeting type, duration, timezone, and participant preferences.
              </CardDescription>
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <div className="flex items-center space-x-3">
                <div className="p-2 bg-purple-100 rounded-lg">
                  <Users className="h-6 w-6 text-purple-600" />
                </div>
                <CardTitle className="text-lg">Multi-Party Coordination</CardTitle>
              </div>
            </CardHeader>
            <CardContent>
              <CardDescription>
                Automatically coordinates schedules between candidates, recruiters, 
                and hiring managers to find mutually convenient times.
              </CardDescription>
            </CardContent>
          </Card>
        </div>

        {/* Benefits */}
        <Card className="mb-8">
          <CardHeader>
            <CardTitle className="flex items-center">
              <CheckCircle className="h-5 w-5 mr-2 text-green-600" />
              Why Choose AI-Powered Scheduling?
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="space-y-4">
                <div className="flex items-start space-x-3">
                  <div className="w-2 h-2 bg-green-500 rounded-full mt-2"></div>
                  <div>
                    <h4 className="font-semibold text-gray-900">75% Reduction in Scheduling Conflicts</h4>
                    <p className="text-sm text-gray-600">AI analyzes patterns and prevents double-booking</p>
                  </div>
                </div>
                <div className="flex items-start space-x-3">
                  <div className="w-2 h-2 bg-blue-500 rounded-full mt-2"></div>
                  <div>
                    <h4 className="font-semibold text-gray-900">50% Faster Scheduling</h4>
                    <p className="text-sm text-gray-600">Automated process eliminates back-and-forth emails</p>
                  </div>
                </div>
                <div className="flex items-start space-x-3">
                  <div className="w-2 h-2 bg-purple-500 rounded-full mt-2"></div>
                  <div>
                    <h4 className="font-semibold text-gray-900">Smart Time Zone Handling</h4>
                    <p className="text-sm text-gray-600">Automatically adjusts for different time zones</p>
                  </div>
                </div>
              </div>
              <div className="space-y-4">
                <div className="flex items-start space-x-3">
                  <div className="w-2 h-2 bg-orange-500 rounded-full mt-2"></div>
                  <div>
                    <h4 className="font-semibold text-gray-900">Automated Reminders</h4>
                    <p className="text-sm text-gray-600">Sends smart reminders to reduce no-shows</p>
                  </div>
                </div>
                <div className="flex items-start space-x-3">
                  <div className="w-2 h-2 bg-red-500 rounded-full mt-2"></div>
                  <div>
                    <h4 className="font-semibold text-gray-900">Meeting Link Generation</h4>
                    <p className="text-sm text-gray-600">Automatically creates video/phone meeting links</p>
                  </div>
                </div>
                <div className="flex items-start space-x-3">
                  <div className="w-2 h-2 bg-indigo-500 rounded-full mt-2"></div>
                  <div>
                    <h4 className="font-semibold text-gray-900">Rescheduling Made Easy</h4>
                    <p className="text-sm text-gray-600">AI-powered conflict resolution for changes</p>
                  </div>
                </div>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Main Scheduling Interface */}
        <AutonomousSchedulingInterface />

        {/* How It Works */}
        <Card className="mt-8">
          <CardHeader>
            <CardTitle>How AI-Powered Scheduling Works</CardTitle>
            <CardDescription>
              Our autonomous scheduling system uses advanced AI to streamline the interview process
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
              <div className="text-center">
                <div className="w-12 h-12 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-3">
                  <Calendar className="h-6 w-6 text-blue-600" />
                </div>
                <h3 className="font-semibold mb-2">1. Calendar Analysis</h3>
                <p className="text-sm text-gray-600">
                  AI analyzes both parties' calendars to identify available time slots
                </p>
              </div>
              
              <div className="text-center">
                <div className="w-12 h-12 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-3">
                  <Brain className="h-6 w-6 text-green-600" />
                </div>
                <h3 className="font-semibold mb-2">2. AI Optimization</h3>
                <p className="text-sm text-gray-600">
                  Machine learning algorithms find the most suitable time slots
                </p>
              </div>
              
              <div className="text-center">
                <div className="w-12 h-12 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-3">
                  <Clock className="h-6 w-6 text-purple-600" />
                </div>
                <h3 className="font-semibold mb-2">3. Automatic Booking</h3>
                <p className="text-sm text-gray-600">
                  System automatically creates calendar events and sends invitations
                </p>
              </div>
              
              <div className="text-center">
                <div className="w-12 h-12 bg-orange-100 rounded-full flex items-center justify-center mx-auto mb-3">
                  <Users className="h-6 w-6 text-orange-600" />
                </div>
                <h3 className="font-semibold mb-2">4. Confirmation</h3>
                <p className="text-sm text-gray-600">
                  All parties receive confirmation with meeting details and links
                </p>
              </div>
            </div>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
