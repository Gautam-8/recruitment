"use client";

import React, { useState, useEffect } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { 
  Calendar, 
  Clock, 
  Video, 
  Phone, 
  MapPin, 
  Users, 
  Brain,
  CheckCircle,
  XCircle,
  AlertCircle,
  RefreshCw,
  Plus,
  Edit,
  Trash2
} from "lucide-react";

interface TimeSlot {
  start_time: string;
  end_time: string;
  available: boolean;
  meeting_type?: string;
  confidence?: number;
}

interface SchedulingRequest {
  candidate_id: string;
  employer_id: string;
  job_id: string;
  application_id: string;
  preferred_dates: string[];
  duration_minutes: number;
  meeting_type: string;
  timezone: string;
}

interface SchedulingResult {
  success: boolean;
  scheduled_time?: string;
  duration_minutes?: number;
  meeting_type?: string;
  meeting_link?: string;
  timezone?: string;
  alternative_slots?: Array<{
    start_time: string;
    end_time: string;
    confidence: number;
  }>;
  message?: string;
  suggestions?: string[];
}

export default function AutonomousSchedulingInterface() {
  const [isLoading, setIsLoading] = useState(false);
  const [schedulingRequest, setSchedulingRequest] = useState<SchedulingRequest>({
    candidate_id: "candidate-123",
    employer_id: "employer-456",
    job_id: "job-789",
    application_id: "app-101",
    preferred_dates: [],
    duration_minutes: 60,
    meeting_type: "video",
    timezone: "UTC"
  });
  const [schedulingResult, setSchedulingResult] = useState<SchedulingResult | null>(null);
  const [availability, setAvailability] = useState<TimeSlot[]>([]);
  const [showSuggestions, setShowSuggestions] = useState(false);

  // Mock data for demonstration
  useEffect(() => {
    // Generate mock availability
    const mockAvailability: TimeSlot[] = [];
    const today = new Date();
    
    for (let i = 0; i < 7; i++) {
      const date = new Date(today);
      date.setDate(today.getDate() + i);
      
      // Skip weekends
      if (date.getDay() === 0 || date.getDay() === 6) continue;
      
      // Generate time slots for business hours
      for (let hour = 9; hour < 17; hour++) {
        const startTime = new Date(date);
        startTime.setHours(hour, 0, 0, 0);
        
        const endTime = new Date(startTime);
        endTime.setHours(hour + 1, 0, 0, 0);
        
        mockAvailability.push({
          start_time: startTime.toISOString(),
          end_time: endTime.toISOString(),
          available: Math.random() > 0.3, // 70% availability
          meeting_type: "video",
          confidence: Math.random() * 0.4 + 0.6 // 0.6-1.0 confidence
        });
      }
    }
    
    setAvailability(mockAvailability);
  }, []);

  const handleScheduleInterview = async () => {
    setIsLoading(true);
    
    try {
      // Mock API call
      await new Promise(resolve => setTimeout(resolve, 2000));
      
      // Mock successful scheduling result
      const mockResult: SchedulingResult = {
        success: true,
        scheduled_time: "2024-01-15T14:00:00Z",
        duration_minutes: 60,
        meeting_type: "video",
        meeting_link: "https://meet.google.com/abc-defg-hij",
        timezone: "UTC",
        alternative_slots: [
          {
            start_time: "2024-01-15T15:00:00Z",
            end_time: "2024-01-15T16:00:00Z",
            confidence: 0.85
          },
          {
            start_time: "2024-01-16T10:00:00Z",
            end_time: "2024-01-16T11:00:00Z",
            confidence: 0.78
          }
        ]
      };
      
      setSchedulingResult(mockResult);
    } catch (error) {
      setSchedulingResult({
        success: false,
        message: "Failed to schedule interview. Please try again."
      });
    } finally {
      setIsLoading(false);
    }
  };

  const handleReschedule = async (interviewId: string, newTime: string) => {
    setIsLoading(true);
    
    try {
      // Mock rescheduling
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      setSchedulingResult(prev => prev ? {
        ...prev,
        scheduled_time: newTime,
        message: "Interview successfully rescheduled!"
      } : null);
    } catch (error) {
      console.error("Rescheduling failed:", error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleCancel = async (interviewId: string, reason: string) => {
    setIsLoading(true);
    
    try {
      // Mock cancellation
      await new Promise(resolve => setTimeout(resolve, 1000));
      
      setSchedulingResult({
        success: false,
        message: `Interview cancelled: ${reason}`
      });
    } catch (error) {
      console.error("Cancellation failed:", error);
    } finally {
      setIsLoading(false);
    }
  };

  const getMeetingTypeIcon = (type: string) => {
    switch (type) {
      case "video": return <Video className="h-4 w-4" />;
      case "phone": return <Phone className="h-4 w-4" />;
      case "in_person": return <MapPin className="h-4 w-4" />;
      default: return <Calendar className="h-4 w-4" />;
    }
  };

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.8) return "bg-green-100 text-green-800";
    if (confidence >= 0.6) return "bg-yellow-100 text-yellow-800";
    return "bg-red-100 text-red-800";
  };

  return (
    <div className="max-w-4xl mx-auto p-6 space-y-6">
      {/* Header */}
      <div className="text-center">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">
          AI-Powered Interview Scheduling
        </h1>
        <p className="text-gray-600">
          Automatically find the best time slots for interviews using AI
        </p>
      </div>

      {/* Scheduling Request Form */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center">
            <Brain className="h-5 w-5 mr-2 text-blue-600" />
            Schedule Interview
          </CardTitle>
          <CardDescription>
            Configure the interview parameters and let AI find the optimal time
          </CardDescription>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Duration (minutes)
              </label>
              <select
                value={schedulingRequest.duration_minutes}
                onChange={(e) => setSchedulingRequest(prev => ({
                  ...prev,
                  duration_minutes: parseInt(e.target.value)
                }))}
                className="w-full p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
              >
                <option value={30}>30 minutes</option>
                <option value={45}>45 minutes</option>
                <option value={60}>60 minutes</option>
                <option value={90}>90 minutes</option>
                <option value={120}>120 minutes</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-2">
                Meeting Type
              </label>
              <select
                value={schedulingRequest.meeting_type}
                onChange={(e) => setSchedulingRequest(prev => ({
                  ...prev,
                  meeting_type: e.target.value
                }))}
                className="w-full p-2 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500"
              >
                <option value="video">Video Call</option>
                <option value="phone">Phone Call</option>
                <option value="in_person">In-Person</option>
                <option value="technical">Technical Interview</option>
              </select>
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Preferred Dates
            </label>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
              {Array.from({ length: 7 }, (_, i) => {
                const date = new Date();
                date.setDate(date.getDate() + i);
                const dateStr = date.toISOString().split('T')[0];
                const isSelected = schedulingRequest.preferred_dates.includes(dateStr);
                
                return (
                  <button
                    key={i}
                    onClick={() => {
                      setSchedulingRequest(prev => ({
                        ...prev,
                        preferred_dates: isSelected
                          ? prev.preferred_dates.filter(d => d !== dateStr)
                          : [...prev.preferred_dates, dateStr]
                      }));
                    }}
                    className={`p-2 text-sm border rounded-md transition-colors ${
                      isSelected
                        ? "border-blue-500 bg-blue-50 text-blue-700"
                        : "border-gray-300 hover:border-gray-400"
                    }`}
                  >
                    {date.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' })}
                  </button>
                );
              })}
            </div>
          </div>

          <Button
            onClick={handleScheduleInterview}
            disabled={isLoading || schedulingRequest.preferred_dates.length === 0}
            className="w-full"
          >
            {isLoading ? (
              <>
                <RefreshCw className="h-4 w-4 mr-2 animate-spin" />
                AI is finding the best time...
              </>
            ) : (
              <>
                <Brain className="h-4 w-4 mr-2" />
                Schedule with AI
              </>
            )}
          </Button>
        </CardContent>
      </Card>

      {/* Scheduling Result */}
      {schedulingResult && (
        <Card>
          <CardHeader>
            <CardTitle className="flex items-center">
              {schedulingResult.success ? (
                <CheckCircle className="h-5 w-5 mr-2 text-green-600" />
              ) : (
                <XCircle className="h-5 w-5 mr-2 text-red-600" />
              )}
              Scheduling Result
            </CardTitle>
          </CardHeader>
          <CardContent>
            {schedulingResult.success ? (
              <div className="space-y-4">
                <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                  <h3 className="font-semibold text-green-900 mb-2">
                    Interview Successfully Scheduled!
                  </h3>
                  <div className="space-y-2 text-sm text-green-800">
                    <div className="flex items-center">
                      <Calendar className="h-4 w-4 mr-2" />
                      <strong>Date & Time:</strong> {new Date(schedulingResult.scheduled_time!).toLocaleString()}
                    </div>
                    <div className="flex items-center">
                      <Clock className="h-4 w-4 mr-2" />
                      <strong>Duration:</strong> {schedulingResult.duration_minutes} minutes
                    </div>
                    <div className="flex items-center">
                      {getMeetingTypeIcon(schedulingResult.meeting_type!)}
                      <span className="ml-2"><strong>Type:</strong> {schedulingResult.meeting_type}</span>
                    </div>
                    {schedulingResult.meeting_link && (
                      <div className="flex items-center">
                        <Video className="h-4 w-4 mr-2" />
                        <strong>Meeting Link:</strong> 
                        <a href={schedulingResult.meeting_link} className="ml-1 text-blue-600 hover:underline">
                          Join Meeting
                        </a>
                      </div>
                    )}
                  </div>
                </div>

                {/* Alternative Slots */}
                {schedulingResult.alternative_slots && schedulingResult.alternative_slots.length > 0 && (
                  <div>
                    <h4 className="font-semibold text-gray-900 mb-3">Alternative Time Slots</h4>
                    <div className="space-y-2">
                      {schedulingResult.alternative_slots.map((slot, index) => (
                        <div key={index} className="flex items-center justify-between p-3 border border-gray-200 rounded-lg">
                          <div className="flex items-center space-x-3">
                            <Calendar className="h-4 w-4 text-gray-500" />
                            <span className="text-sm">
                              {new Date(slot.start_time).toLocaleString()}
                            </span>
                            <Badge className={getConfidenceColor(slot.confidence)}>
                              {Math.round(slot.confidence * 100)}% match
                            </Badge>
                          </div>
                          <Button
                            size="sm"
                            variant="outline"
                            onClick={() => handleReschedule("interview-123", slot.start_time)}
                            disabled={isLoading}
                          >
                            <Edit className="h-3 w-3 mr-1" />
                            Reschedule
                          </Button>
                        </div>
                      ))}
                    </div>
                  </div>
                )}

                {/* Action Buttons */}
                <div className="flex space-x-3">
                  <Button
                    variant="outline"
                    onClick={() => handleReschedule("interview-123", "2024-01-16T10:00:00Z")}
                    disabled={isLoading}
                  >
                    <Edit className="h-4 w-4 mr-2" />
                    Reschedule
                  </Button>
                  <Button
                    variant="destructive"
                    onClick={() => handleCancel("interview-123", "Schedule conflict")}
                    disabled={isLoading}
                  >
                    <Trash2 className="h-4 w-4 mr-2" />
                    Cancel
                  </Button>
                </div>
              </div>
            ) : (
              <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                <h3 className="font-semibold text-red-900 mb-2">
                  Scheduling Failed
                </h3>
                <p className="text-red-800 mb-3">{schedulingResult.message}</p>
                
                {schedulingResult.suggestions && (
                  <div>
                    <h4 className="font-semibold text-red-900 mb-2">AI Suggestions:</h4>
                    <ul className="list-disc list-inside text-sm text-red-800 space-y-1">
                      {schedulingResult.suggestions.map((suggestion, index) => (
                        <li key={index}>{suggestion}</li>
                      ))}
                    </ul>
                  </div>
                )}
                
                <Button
                  onClick={() => setShowSuggestions(!showSuggestions)}
                  variant="outline"
                  className="mt-3"
                >
                  <AlertCircle className="h-4 w-4 mr-2" />
                  Get More Suggestions
                </Button>
              </div>
            )}
          </CardContent>
        </Card>
      )}

      {/* Availability Preview */}
      <Card>
        <CardHeader>
          <CardTitle className="flex items-center">
            <Users className="h-5 w-5 mr-2 text-purple-600" />
            Availability Preview
          </CardTitle>
          <CardDescription>
            AI analyzes both parties' calendars to find optimal slots
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            {availability.slice(0, 12).map((slot, index) => (
              <div
                key={index}
                className={`p-3 border rounded-lg text-sm ${
                  slot.available
                    ? "border-green-200 bg-green-50"
                    : "border-gray-200 bg-gray-50"
                }`}
              >
                <div className="flex items-center justify-between mb-1">
                  <span className="font-medium">
                    {new Date(slot.start_time).toLocaleDateString()}
                  </span>
                  {slot.available && slot.confidence && (
                    <Badge className={getConfidenceColor(slot.confidence)}>
                      {Math.round(slot.confidence * 100)}%
                    </Badge>
                  )}
                </div>
                <div className="flex items-center text-gray-600">
                  <Clock className="h-3 w-3 mr-1" />
                  {new Date(slot.start_time).toLocaleTimeString([], { 
                    hour: '2-digit', 
                    minute: '2-digit' 
                  })}
                </div>
                <div className="flex items-center text-gray-600">
                  {getMeetingTypeIcon(slot.meeting_type || "video")}
                  <span className="ml-1 capitalize">{slot.meeting_type || "video"}</span>
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
