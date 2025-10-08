"""
Autonomous Interview Scheduling Service with Calendar Integration
"""

import os
from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime, timedelta, timezone
from dataclasses import dataclass
from enum import Enum
import json
import uuid

from langchain_google_genai import ChatGoogleGenerativeAI
from app.core.config import settings

class CalendarProvider(str, Enum):
    GOOGLE = "google"
    OUTLOOK = "outlook"
    CALENDLY = "calendly"

class MeetingType(str, Enum):
    PHONE = "phone"
    VIDEO = "video"
    IN_PERSON = "in_person"
    TECHNICAL = "technical"

@dataclass
class TimeSlot:
    start_time: datetime
    end_time: datetime
    timezone: str
    available: bool = True
    meeting_type: Optional[MeetingType] = None

@dataclass
class CalendarEvent:
    id: str
    title: str
    start_time: datetime
    end_time: datetime
    attendees: List[str]
    meeting_link: Optional[str] = None
    location: Optional[str] = None
    description: Optional[str] = None

@dataclass
class SchedulingRequest:
    candidate_id: str
    employer_id: str
    job_id: str
    application_id: str
    preferred_dates: List[datetime]
    duration_minutes: int = 60
    meeting_type: MeetingType = MeetingType.VIDEO
    timezone: str = "UTC"
    constraints: Dict[str, Any] = None

class CalendarIntegrationService:
    """Service for integrating with various calendar providers"""
    
    def __init__(self):
        self.google_client_id = settings.google_calendar_client_id
        self.google_client_secret = settings.google_calendar_client_secret
        self.outlook_client_id = settings.outlook_client_id
        self.outlook_client_secret = settings.outlook_client_secret
    
    async def get_availability(self, user_id: str, provider: CalendarProvider, 
                             start_date: datetime, end_date: datetime) -> List[TimeSlot]:
        """Get user's availability from their calendar"""
        
        if provider == CalendarProvider.GOOGLE:
            return await self._get_google_availability(user_id, start_date, end_date)
        elif provider == CalendarProvider.OUTLOOK:
            return await self._get_outlook_availability(user_id, start_date, end_date)
        elif provider == CalendarProvider.CALENDLY:
            return await self._get_calendly_availability(user_id, start_date, end_date)
        else:
            raise ValueError(f"Unsupported calendar provider: {provider}")
    
    async def _get_google_availability(self, user_id: str, start_date: datetime, 
                                    end_date: datetime) -> List[TimeSlot]:
        """Get availability from Google Calendar"""
        # TODO: Implement Google Calendar API integration
        # For now, return mock availability
        return self._generate_mock_availability(start_date, end_date)
    
    async def _get_outlook_availability(self, user_id: str, start_date: datetime, 
                                     end_date: datetime) -> List[TimeSlot]:
        """Get availability from Outlook Calendar"""
        # TODO: Implement Outlook Calendar API integration
        # For now, return mock availability
        return self._generate_mock_availability(start_date, end_date)
    
    async def _get_calendly_availability(self, user_id: str, start_date: datetime, 
                                       end_date: datetime) -> List[TimeSlot]:
        """Get availability from Calendly"""
        # TODO: Implement Calendly API integration
        # For now, return mock availability
        return self._generate_mock_availability(start_date, end_date)
    
    def _generate_mock_availability(self, start_date: datetime, end_date: datetime) -> List[TimeSlot]:
        """Generate mock availability for testing"""
        slots = []
        current = start_date.replace(hour=9, minute=0, second=0, microsecond=0)
        
        while current < end_date:
            # Skip weekends
            if current.weekday() < 5:  # Monday = 0, Sunday = 6
                # Business hours: 9 AM to 5 PM
                for hour in range(9, 17):
                    slot_start = current.replace(hour=hour, minute=0)
                    slot_end = slot_start + timedelta(hours=1)
                    
                    # Randomly make some slots unavailable
                    available = (hour + current.day) % 3 != 0
                    
                    slots.append(TimeSlot(
                        start_time=slot_start,
                        end_time=slot_end,
                        timezone="UTC",
                        available=available
                    ))
            
            current += timedelta(days=1)
        
        return slots
    
    async def create_event(self, event: CalendarEvent, provider: CalendarProvider) -> bool:
        """Create a calendar event"""
        
        if provider == CalendarProvider.GOOGLE:
            return await self._create_google_event(event)
        elif provider == CalendarProvider.OUTLOOK:
            return await self._create_outlook_event(event)
        elif provider == CalendarProvider.CALENDLY:
            return await self._create_calendly_event(event)
        else:
            raise ValueError(f"Unsupported calendar provider: {provider}")
    
    async def _create_google_event(self, event: CalendarEvent) -> bool:
        """Create event in Google Calendar"""
        # TODO: Implement Google Calendar event creation
        print(f"Creating Google Calendar event: {event.title} at {event.start_time}")
        return True
    
    async def _create_outlook_event(self, event: CalendarEvent) -> bool:
        """Create event in Outlook Calendar"""
        # TODO: Implement Outlook Calendar event creation
        print(f"Creating Outlook Calendar event: {event.title} at {event.start_time}")
        return True
    
    async def _create_calendly_event(self, event: CalendarEvent) -> bool:
        """Create event in Calendly"""
        # TODO: Implement Calendly event creation
        print(f"Creating Calendly event: {event.title} at {event.start_time}")
        return True

class AutonomousSchedulingService:
    """AI-powered autonomous interview scheduling service"""
    
    def __init__(self):
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-pro",
            google_api_key=settings.gemini_api_key,
            temperature=0.2
        )
        self.calendar_service = CalendarIntegrationService()
    
    async def schedule_interview(self, request: SchedulingRequest) -> Dict[str, Any]:
        """Autonomously schedule an interview using AI"""
        
        try:
            # Step 1: Get availability for both parties
            candidate_availability = await self._get_user_availability(
                request.candidate_id, request.preferred_dates
            )
            employer_availability = await self._get_user_availability(
                request.employer_id, request.preferred_dates
            )
            
            # Step 2: Find optimal time slots using AI
            optimal_slots = await self._find_optimal_slots(
                candidate_availability, employer_availability, request
            )
            
            if not optimal_slots:
                return {
                    "success": False,
                    "message": "No suitable time slots found",
                    "suggestions": await self._generate_scheduling_suggestions(request)
                }
            
            # Step 3: Select the best slot
            best_slot = optimal_slots[0]
            
            # Step 4: Create calendar events
            meeting_link = await self._generate_meeting_link(request.meeting_type)
            
            candidate_event = CalendarEvent(
                id=str(uuid.uuid4()),
                title=f"Interview - {request.job_id}",
                start_time=best_slot.start_time,
                end_time=best_slot.end_time,
                attendees=[request.candidate_id, request.employer_id],
                meeting_link=meeting_link,
                description=f"Interview for application {request.application_id}"
            )
            
            employer_event = CalendarEvent(
                id=str(uuid.uuid4()),
                title=f"Interview with Candidate - {request.candidate_id}",
                start_time=best_slot.start_time,
                end_time=best_slot.end_time,
                attendees=[request.candidate_id, request.employer_id],
                meeting_link=meeting_link,
                description=f"Interview for job {request.job_id}"
            )
            
            # Step 5: Send calendar invites
            candidate_success = await self.calendar_service.create_event(
                candidate_event, CalendarProvider.GOOGLE
            )
            employer_success = await self.calendar_service.create_event(
                employer_event, CalendarProvider.GOOGLE
            )
            
            if candidate_success and employer_success:
                # Step 6: Send confirmation notifications
                await self._send_confirmation_notifications(request, best_slot, meeting_link)
                
                return {
                    "success": True,
                    "scheduled_time": best_slot.start_time.isoformat(),
                    "duration_minutes": request.duration_minutes,
                    "meeting_type": request.meeting_type.value,
                    "meeting_link": meeting_link,
                    "timezone": request.timezone,
                    "alternative_slots": [
                        {
                            "start_time": slot.start_time.isoformat(),
                            "end_time": slot.end_time.isoformat(),
                            "confidence": slot.confidence if hasattr(slot, 'confidence') else 0.8
                        }
                        for slot in optimal_slots[1:3]  # Next 2 alternatives
                    ]
                }
            else:
                return {
                    "success": False,
                    "message": "Failed to create calendar events",
                    "error": "Calendar integration error"
                }
                
        except Exception as e:
            return {
                "success": False,
                "message": f"Scheduling failed: {str(e)}",
                "error": str(e)
            }
    
    async def _get_user_availability(self, user_id: str, preferred_dates: List[datetime]) -> List[TimeSlot]:
        """Get user's availability from their calendar"""
        
        # Determine user's calendar provider (would be stored in user preferences)
        provider = CalendarProvider.GOOGLE  # Default for now
        
        start_date = min(preferred_dates) - timedelta(days=1)
        end_date = max(preferred_dates) + timedelta(days=1)
        
        return await self.calendar_service.get_availability(
            user_id, provider, start_date, end_date
        )
    
    async def _find_optimal_slots(self, candidate_slots: List[TimeSlot], 
                                employer_slots: List[TimeSlot], 
                                request: SchedulingRequest) -> List[TimeSlot]:
        """Use AI to find optimal scheduling slots"""
        
        # Find overlapping available slots
        overlapping_slots = []
        
        for candidate_slot in candidate_slots:
            if not candidate_slot.available:
                continue
                
            for employer_slot in employer_slots:
                if not employer_slot.available:
                    continue
                
                # Check if slots overlap
                if (candidate_slot.start_time <= employer_slot.end_time and
                    candidate_slot.end_time >= employer_slot.start_time):
                    
                    # Calculate overlap duration
                    overlap_start = max(candidate_slot.start_time, employer_slot.start_time)
                    overlap_end = min(candidate_slot.end_time, employer_slot.end_time)
                    overlap_duration = (overlap_end - overlap_start).total_seconds() / 60
                    
                    if overlap_duration >= request.duration_minutes:
                        optimal_slot = TimeSlot(
                            start_time=overlap_start,
                            end_time=overlap_start + timedelta(minutes=request.duration_minutes),
                            timezone=request.timezone,
                            available=True,
                            meeting_type=request.meeting_type
                        )
                        optimal_slot.confidence = await self._calculate_slot_confidence(
                            optimal_slot, request
                        )
                        overlapping_slots.append(optimal_slot)
        
        # Sort by AI-calculated confidence score
        overlapping_slots.sort(key=lambda x: x.confidence, reverse=True)
        
        return overlapping_slots
    
    async def _calculate_slot_confidence(self, slot: TimeSlot, request: SchedulingRequest) -> float:
        """Use AI to calculate confidence score for a time slot"""
        
        prompt = f"""
        Calculate a confidence score (0-1) for scheduling an interview at this time:
        
        Time: {slot.start_time.strftime('%Y-%m-%d %H:%M')}
        Duration: {request.duration_minutes} minutes
        Meeting Type: {request.meeting_type.value}
        Timezone: {request.timezone}
        
        Consider factors like:
        - Time of day (business hours vs after hours)
        - Day of week (weekday vs weekend)
        - Meeting type appropriateness
        - Duration suitability
        
        Return only a number between 0 and 1.
        """
        
        try:
            response = self.llm.invoke(prompt)
            confidence = float(response.content.strip())
            return max(0.0, min(1.0, confidence))  # Clamp between 0 and 1
        except:
            # Fallback scoring logic
            hour = slot.start_time.hour
            weekday = slot.start_time.weekday()
            
            score = 0.5  # Base score
            
            # Business hours bonus
            if 9 <= hour <= 17:
                score += 0.3
            
            # Weekday bonus
            if weekday < 5:
                score += 0.2
            
            return min(1.0, score)
    
    async def _generate_meeting_link(self, meeting_type: MeetingType) -> str:
        """Generate meeting link based on meeting type"""
        
        if meeting_type == MeetingType.VIDEO:
            # Generate Zoom/Google Meet link
            return f"https://meet.google.com/abc-defg-hij"  # Mock link
        elif meeting_type == MeetingType.PHONE:
            return "+1-555-123-4567"  # Mock phone number
        elif meeting_type == MeetingType.IN_PERSON:
            return "Office Building A, Room 101, 123 Main St"  # Mock address
        else:
            return f"https://interview.talentflow.ai/{uuid.uuid4()}"
    
    async def _send_confirmation_notifications(self, request: SchedulingRequest, 
                                            slot: TimeSlot, meeting_link: str):
        """Send confirmation notifications to both parties"""
        
        # TODO: Implement email/SMS notifications
        print(f"Sending confirmation to candidate {request.candidate_id}")
        print(f"Sending confirmation to employer {request.employer_id}")
        print(f"Interview scheduled for {slot.start_time}")
        print(f"Meeting link: {meeting_link}")
    
    async def _generate_scheduling_suggestions(self, request: SchedulingRequest) -> List[str]:
        """Generate AI-powered scheduling suggestions when no slots are available"""
        
        prompt = f"""
        Generate helpful suggestions for rescheduling an interview when no suitable time slots are found:
        
        Request Details:
        - Duration: {request.duration_minutes} minutes
        - Meeting Type: {request.meeting_type.value}
        - Preferred Dates: {[d.strftime('%Y-%m-%d') for d in request.preferred_dates]}
        
        Provide 3-5 practical suggestions for resolving the scheduling conflict.
        """
        
        try:
            response = self.llm.invoke(prompt)
            suggestions = response.content.split('\n')
            return [s.strip() for s in suggestions if s.strip()]
        except:
            return [
                "Consider extending the scheduling window by a few days",
                "Try scheduling during different time slots (morning vs afternoon)",
                "Consider shorter interview duration if appropriate",
                "Check for alternative meeting types (phone vs video)",
                "Contact both parties to find mutually convenient times"
            ]
    
    async def reschedule_interview(self, interview_id: str, new_time: datetime) -> Dict[str, Any]:
        """Reschedule an existing interview"""
        
        # TODO: Implement interview rescheduling logic
        return {
            "success": True,
            "message": f"Interview rescheduled to {new_time}",
            "new_time": new_time.isoformat()
        }
    
    async def cancel_interview(self, interview_id: str, reason: str) -> Dict[str, Any]:
        """Cancel an interview with AI-powered conflict resolution"""
        
        # TODO: Implement interview cancellation logic
        return {
            "success": True,
            "message": f"Interview cancelled: {reason}",
            "cancellation_reason": reason
        }
