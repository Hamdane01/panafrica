from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
from enum import Enum
from datetime import datetime, date


class ApplicationStatusEnum(str, Enum):
    pending = "pending"
    validated = "validated"
    rejected = "rejected"
    rejected_registration = "rejected_registration"
    accepted = "accepted"
    waitlisted = "waitlisted"
    enrolled = "enrolled"


class PeriodEnum(str, Enum):
    day = "day"
    week = "week"
    month = "month"


# Input schemas
class StatisticsFilterInput(BaseModel):
    school_id: Optional[int] = None
    student_id: Optional[int] = None
    session_id: Optional[int] = None
    period: Optional[PeriodEnum] = PeriodEnum.month


# Output schemas for basic statistics
class RegistrationStatistics(BaseModel):
    pending: int
    validated: int
    rejected: int
    accepted: int
    waitlisted: int
    total: int
    finalized: int


class CountryDistributionadmin(BaseModel):
    country: str
    country_iso: str
    count: int


class ProgramDistribution(BaseModel):
    program: str
    count: int


class RegistrationTrend(BaseModel):
    period: str
    count: int


class RegistrationTrends(BaseModel):
    daily: List[RegistrationTrend]
    weekly: List[RegistrationTrend]
    monthly: List[RegistrationTrend]


class ApplicationStatus(BaseModel):
    program: str
    school: str
    status: str
    date: str


class RateValue(BaseModel):
    rate: float
    total: int


class ConversionRates(BaseModel):
    validation_rate: RateValue
    acceptance_rate: RateValue
    enrollment_rate: RateValue
    overall_conversion: RateValue
    total_applications: RateValue


class EducationLevelStatistic(BaseModel):
    level_name: str
    level_type: str
    student_count: int


class DocumentSubmissionStatistic(BaseModel):
    document_name: str
    is_required: bool
    submitted_count: int
    validated_count: int
    rejected_count: int
    pending_count: int


class SchoolPerformanceMetric(BaseModel):
    school_id: int
    school_name: str
    applications_count: int
    accepted_count: int
    enrolled_count: int
    acceptance_rate: float
    enrollment_rate: float


class InterviewStatistics(BaseModel):
    total_interviews: int
    pending_interviews: int
    scheduled_interviews: int
    completed_interviews: int
    completion_rate: float


class PaymentMethodStat(BaseModel):
    method: str
    count: int
    amount: float


class PaymentAnalytics(BaseModel):
    total_amount: float
    total_payments: int
    successful_amount: float
    pending_amount: float
    failed_amount: float
    success_rate: float
    payment_methods: List[PaymentMethodStat]


class InfoRequestTypeCount(BaseModel):
    """Structure for per-type counts of information requests"""
    PENDING: int = 0
    NEEDS_MORE_INFO: int = 0
    RESPONDED: int = 0
    CLOSED: int = 0


class InfoRequestStatistics(BaseModel):
    by_type: Dict[str, Dict[str, int]]  # Changed to match the actual structure
    avg_resolution_hours: float
    total_requests: int
    unresolved_requests: int


class TopSchool(BaseModel):
    """Information sur une école bien notée"""
    school_id: int
    school_name: str
    site_id: int
    site_name: str
    avg_rating: float
    ratings_count: int
    rating_distribution: Dict[str, int]


class RatingTrend(BaseModel):
    """Tendance des évaluations par mois"""
    month: str
    count: int
    avg_rating: float


class RecentComment(BaseModel):
    """Commentaire récent d'un étudiant"""
    id: int
    rating: float
    comment: str
    student_name: str
    school_site: str
    date: str


class RatingStatistics(BaseModel):
    """Statistiques complètes des évaluations"""
    avg_rating: float
    total_ratings: int
    top_schools: List[TopSchool]
    distribution: Dict[str, int]
    trend: List[RatingTrend] 
    recent_comments: List[RecentComment]


class CityData(BaseModel):
    city_id: int
    city_name: str
    applications_count: int


class GeographicStatistic(BaseModel):
    country_id: int
    country_name: str
    total_applications: int
    cities: List[CityData]


class DomainPopularity(BaseModel):
    domain_id: int
    domain_name: str
    applications_count: int


class DomainBackground(BaseModel):
    domain_id: int
    domain_name: str
    backgrounds: Dict[str, int]


class DomainStatistics(BaseModel):
    popularity: List[DomainPopularity]
    background_transitions: List[DomainBackground]


# School admin dashboard schemas
class SchoolOverview(BaseModel):
    school_name: Optional[str] = None
    school_type: Optional[str] = None
    year_founded: Optional[int] = None
    school_sites_count: int
    total_applications: int
    applications_by_status: Dict[str, int]
    completed_applications: int
    completion_rate: float


class SchoolSiteFinancial(BaseModel):
    total_amount: float
    total_payments: int
    successful_amount: float
    payment_rate: float
    average_payment: float


class SchoolSiteStatistic(BaseModel):
    site_id: int
    site_name: str
    address: Optional[str] = None
    city: Optional[str] = None
    country: Optional[str] = None
    total_applications: int
    applications_by_status: Dict[str, int]
    completed_applications: int
    completion_rate: float
    financial_summary: SchoolSiteFinancial
    rating: float


class MonthlyTrend(BaseModel):
    month: str
    count: int


class MonthlyRevenue(BaseModel):
    month: str
    amount: float


class RevenueByCategory(BaseModel):
    category: str
    amount: float


class FinancialSummary(BaseModel):
    total_amount: float
    total_payments: int
    successful_amount: float
    pending_amount: float
    failed_amount: float
    success_rate: float


class SchoolFinancialStatistics(BaseModel):
    summary: FinancialSummary
    payment_methods: List[PaymentMethodStat]
    monthly_revenue: List[MonthlyRevenue]
    revenue_by_category: List[RevenueByCategory]


class SchoolRegistrationStatistics(BaseModel):
    total_registrations: int
    registrations_by_status: Dict[str, int]
    conversion_rates: ConversionRates
    top_programs: List[Dict[str, Any]]
    monthly_trend: List[MonthlyTrend]


class StudentDemographicDistribution(BaseModel):
    total_students: int
    gender_distribution: Dict[str, int]
    country_distribution: List[Dict[str, Any]]
    education_distribution: List[Dict[str, Any]]
    age_distribution: List[Dict[str, int]]
    previous_domain_distribution: List[Dict[str, Any]]


class ProgramCapacity(BaseModel):
    available_seats: int
    enrolled_students: int
    occupation_rate: float


class ProgramStatistic(BaseModel):
    program_id: int
    program_name: str
    program_code: str
    training_type: str
    domain: Optional[str] = None
    total_applications: int
    applications_by_status: Dict[str, int]
    conversion_rates: Dict[str, float]
    financial_summary: Dict[str, Any]
    capacity: ProgramCapacity


class FunnelStages(BaseModel):
    pending: int
    validated: int
    accepted: int
    enrolled: int
    paid: int


class ConversionFunnel(BaseModel):
    funnel_stages: FunnelStages
    conversion_rates: Dict[str, float]
    drop_off_rates: Dict[str, float]


class DocumentValidationStats(BaseModel):
    global_stats: Dict[str, Any]
    document_details: List[Dict[str, Any]]


class InformationRequestStatistic(BaseModel):
    total_requests: int
    by_status: Dict[str, int]
    by_type: Dict[str, int]
    avg_resolution_time_hours: float
    unresolved_count: int
    unresolved_requests: List[Dict[str, Any]]


class InterviewConversionStats(BaseModel):
    completed_interviews: int
    accepted_after_interview: int
    conversion_rate: float


class InterviewStatistic(BaseModel):
    total_interviews: int
    by_status: Dict[str, int]
    upcoming_count: int
    upcoming_interviews: List[Dict[str, Any]]
    completion_rate: float
    conversion_stats: InterviewConversionStats


class CountryDistribution(BaseModel):
    country_id: int
    country_name: str
    student_count: int


class CityDistribution(BaseModel):
    city_name: str
    student_count: int


class GeographicDistributionStatistics(BaseModel):
    countries: List[CountryDistribution]
    top_cities_by_country: Dict[str, List[CityDistribution]]
    local_vs_international: Dict[str, int]  # keys: "local", "international"
    international_percentage: float


class SatisfactionStatistics(BaseModel):
    avg_rating: float
    total_ratings: int
    rating_distribution: Dict[str, int]
    site_ratings: List[Dict[str, Any]]
    recent_comments: List[Dict[str, Any]]


class CertificateStatistics(BaseModel):
    total_certificates: int
    by_type: List[Dict[str, Any]]
    by_program: List[Dict[str, Any]]
    by_site: List[Dict[str, Any]]
    monthly_trend: List[Dict[str, Any]]


class SchoolAdminDashboardKPIs(BaseModel):
    total_applications: int
    enrolled_students: int
    conversion_rate: float
    total_revenue: float
    avg_student_rating: float
    international_students_percentage: float
    pending_documents: int
    unresolved_requests: int
    upcoming_interviews: int


class ComprehensiveSchoolDashboard(BaseModel):
    school_overview: Dict[str, Any]
    school_sites: List[Dict[str, Any]]
    registrations: Dict[str, Any]
    finances: Dict[str, Any]
    students: Dict[str, Any]
    programs: List[Dict[str, Any]]
    conversion_funnel: Dict[str, Any]
    documents: Dict[str, Any]
    information_requests: Dict[str, Any]
    interviews: Dict[str, Any]
    geographic_distribution: Dict[str, Any]
    satisfaction: Dict[str, Any]
    certificates: Dict[str, Any]
    kpis: Dict[str, Any]
    conversion_rates: Dict[str, Any]


# Student dashboard schemas
class StudentInfo(BaseModel):
    id: int
    name: str
    email: str
    country: Optional[str] = None
    city: Optional[str] = None
    age: Optional[int] = None


class StudentApplicationDetails(BaseModel):
    id: int
    program: str
    school_site: str
    school: str
    status: str
    date: str


class StudentApplications(BaseModel):
    total: int
    by_status: Dict[str, int]
    details: List[StudentApplicationDetails]


class StudentPayments(BaseModel):
    total_amount: float
    total_payments: int
    paid_amount: float
    pending_amount: float
    payment_rate: float


class StudentDocuments(BaseModel):
    total: int
    valid: int
    invalid: int
    pending: int
    validation_rate: float
    missing_required: List[Dict[str, Any]]

# Sous-modèles pour une meilleure structure
class StudentInfo(BaseModel):
    id: Optional[str] = None
    name: Optional[str] = None
    email: Optional[str] = None
    country: Optional[str] = None
    city: Optional[str] = None
    age: Optional[int] = None
    enrollment_date: Optional[str] = None

class ApplicationDetail(BaseModel):
    id: Optional[int] = None
    program: Optional[str] = None
    school_site: Optional[str] = None
    school: Optional[str] = None
    status: Optional[str] = None
    date: Optional[str] = None

class TimelineStep(BaseModel):
    step: Optional[str] = None
    date: Optional[str] = None
    status: Optional[str] = None
    description: Optional[str] = None
    documents: Optional[List[Dict[str, Any]]] = None
    requirements: Optional[List[str]] = None
    estimation: Optional[str] = None

class ApplicationTimeline(BaseModel):
    id: Optional[int] = None
    program: Optional[str] = None
    school: Optional[str] = None
    status: Optional[str] = None
    date: Optional[str] = None
    timeline: Optional[List[TimelineStep]] = None

class DocumentDetail(BaseModel):
    id: Optional[int] = None
    name: Optional[str] = None
    status: Optional[str] = None
    is_required: Optional[bool] = None
    upload_date: Optional[str] = None
    validation_date: Optional[str] = None
    notes: Optional[str] = None
    file_url: Optional[str] = None

class MissingDocument(BaseModel):
    id: Optional[int] = None
    name: Optional[str] = None
    is_required: Optional[bool] = None

class Documents(BaseModel):
    total: Optional[int] = 0
    valid: Optional[int] = 0
    pending: Optional[int] = 0
    invalid: Optional[int] = 0
    validation_rate: Optional[float] = 0
    documents: Optional[List[DocumentDetail]] = Field(default_factory=list)
    missing_required: Optional[List[MissingDocument]] = Field(default_factory=list)

class Payment(BaseModel):
    id: Optional[int] = None
    amount: Optional[float] = 0.0
    status: Optional[str] = None
    method: Optional[str] = None
    date: Optional[str] = None
    description: Optional[str] = None
    reference: Optional[str] = None
    receipt_url: Optional[str] = None

class UpcomingPayment(BaseModel):
    amount: Optional[float] = 0.0
    due_date: Optional[str] = None
    description: Optional[str] = None

class Payments(BaseModel):
    total_amount: Optional[float] = 0.0
    paid_amount: Optional[float] = 0.0
    pending_amount: Optional[float] = 0.0
    payment_rate: Optional[float] = 0.0
    payments: Optional[List[Payment]] = Field(default_factory=list)
    upcoming_deadlines: Optional[List[UpcomingPayment]] = Field(default_factory=list)

class Applications(BaseModel):
    total: Optional[int] = 0
    by_status: Optional[Dict[str, int]] = Field(default_factory=dict)
    details_by_status: Optional[Dict[str, List[ApplicationDetail]]] = Field(default_factory=dict)
    details: Optional[List[ApplicationDetail]] = Field(default_factory=list)

# Modèle principal
class StudentDashboardStatistics(BaseModel):
    student_info: Optional[StudentInfo] = Field(default_factory=StudentInfo)
    applications: Optional[Applications] = Field(default_factory=Applications)
    application_timeline: Optional[List[ApplicationTimeline]] = Field(default_factory=list)
    documents: Optional[Documents] = Field(default_factory=Documents)
    payments: Optional[Payments] = Field(default_factory=Payments)

    model_config = {
        "arbitrary_types_allowed": True,
        "populate_by_name": True,
        "from_attributes": True,
        "extra": "ignore"  # Ignorer les champs supplémentaires non définis dans le modèle
    }



# Administrative dashboard schemas
class GeneralStats(BaseModel):
    total_schools: int
    total_students: int
    total_applications: int
    enrolled_students: int


class TopCountry(BaseModel):
    country_name: str
    students_count: int


class AdministrativeDashboard(BaseModel):
    general_stats: GeneralStats
    applications_by_status: Dict[str, int]
    financial_summary: Dict[str, Any]
    top_schools: List[Dict[str, Any]]
    top_countries: List[TopCountry]
    monthly_trend: List[Dict[str, Any]]
    rating_statistics: RatingStatistics
    
    
class ChartNameValue(BaseModel):
    name: str
    value: int

class ProfitCountry(BaseModel):
    name: str
    amount: int

class YearlyBreakupStatistics(BaseModel):
    totalRevenue: Optional[int] = None
    growthPercentage: Optional[int] = None
    series: Optional[List[ChartNameValue]] = []
    
class MonthlyEarningsStatistics(BaseModel):
    monthlyEarnings: Optional[int] = None
    growthPercentage: Optional[int] = None
    series: Optional[List[ChartNameValue]] = []

class ProfitByCountryStatistics(BaseModel):
    countries: Optional[List[ProfitCountry]] = []
    series: Optional[List[ChartNameValue]] = []

# Combined statistics responses
class DashboardStatistics(BaseModel):
    registration_summary: RegistrationStatistics
    registrations_by_status: Dict[str, int]
    enrolled_students: int
    total_registrations: int
    program_distribution: List[ProgramDistribution]
    country_distribution_overall: List[CountryDistribution]
    country_distribution_school: Optional[List[CountryDistribution]] = None
    student_applications: Optional[List[ApplicationStatus]] = None
    registration_trends: RegistrationTrends


class ComprehensiveDashboardStatistics(BaseModel):
    # Basic statistics
    registration_summary: RegistrationStatistics
    registrations_by_status: Dict[str, int]
    enrolled_students: int
    total_registrations: int
    
    # Performance analysis
    conversion_rates: ConversionRates
    interview_stats: InterviewStatistics
    payment_analytics: PaymentAnalytics
    
    # Distributions
    program_distribution: List[ProgramDistribution]
    country_distribution_overall: List[CountryDistribution]
    education_level_stats: List[EducationLevelStatistic]
    domain_statistics: DomainStatistics
    
    # Quality analysis
    document_submission_stats: List[DocumentSubmissionStatistic]
    information_request_stats: InfoRequestStatistics
    rating_statistics: RatingStatistics
    
    # Geographic analysis
    geographic_analysis: List[GeographicStatistic]
    
    # School performance
    school_performance: List[SchoolPerformanceMetric]
    
    # Optional school-specific
    country_distribution_school: Optional[List[CountryDistribution]] = None
    
    # Optional student-specific
    student_applications: Optional[List[ApplicationStatus]] = None
    
    # Trends
    registration_trends: RegistrationTrends

