
# Returns yearly revenue breakdown statistics for dashboard.
# 
# Args:
#     db (Session): The database session.
#     year (Optional[int]): Current year to compare with previous.
# 
# Returns:
#     Dict: Yearly revenue breakdown statistics.
def get_yearly_breakup_statistics(db: Session, year: Optional[int] = None):
    try:
        from app.models.v1.payment import Payment
        from datetime import datetime
        
        # Use current year if not specified
        if not year:
            year = datetime.now().year
        
        # Get total revenue for current year
        current_year_revenue = db.query(func.sum(Payment.amount))\
                              .filter(func.extract('year', Payment.date) == year)\
                              .scalar() or 0
        
        # Get total revenue for previous year
        previous_year_revenue = db.query(func.sum(Payment.amount))\
                               .filter(func.extract('year', Payment.date) == year - 1)\
                               .scalar() or 0
        
        # Get total revenue for all other years
        other_years_revenue = db.query(func.sum(Payment.amount))\
                             .filter(func.extract('year', Payment.date) < year - 1)\
                             .scalar() or 0
        
        # Calculate growth percentage compared to previous year
        growth_percentage = 0
        if previous_year_revenue > 0:
            growth_percentage = round(((current_year_revenue - previous_year_revenue) / previous_year_revenue) * 100)
        
        # Convert to integers for cleaner display
        current_year_percentage = round((current_year_revenue / (current_year_revenue + previous_year_revenue + other_years_revenue)) * 100) if (current_year_revenue + previous_year_revenue + other_years_revenue) > 0 else 0
        previous_year_percentage = round((previous_year_revenue / (current_year_revenue + previous_year_revenue + other_years_revenue)) * 100) if (current_year_revenue + previous_year_revenue + other_years_revenue) > 0 else 0
        other_years_percentage = round((other_years_revenue / (current_year_revenue + previous_year_revenue + other_years_revenue)) * 100) if (current_year_revenue + previous_year_revenue + other_years_revenue) > 0 else 0
        
        return {
            "totalRevenue": int(current_year_revenue),
            "growthPercentage": growth_percentage,
            "chart": {
                "series": [current_year_percentage, previous_year_percentage, other_years_percentage],
                "labels": [str(year), str(year - 1), "Autres"]
            }
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Returns monthly earnings statistics for dashboard.
# 
# Args:
#     db (Session): The database session.
#     year (Optional[int]): Year to get monthly data for.
#     month (Optional[int]): Current month to compare with previous.
# 
# Returns:
#     Dict: Monthly earnings statistics.
def get_monthly_earnings_statistics(db: Session, year: Optional[int] = None, month: Optional[int] = None):
    try:
        from app.models.v1.payment import Payment
        from datetime import datetime
        
        # Use current year and month if not specified
        if not year or not month:
            now = datetime.now()
            year = year or now.year
            month = month or now.month
        
        # Get monthly earnings for current month
        current_month_earnings = db.query(func.sum(Payment.amount))\
                                .filter(
                                    func.extract('year', Payment.date) == year,
                                    func.extract('month', Payment.date) == month
                                )\
                                .scalar() or 0
        
        # Get monthly earnings for previous month
        previous_month = month - 1 if month > 1 else 12
        previous_month_year = year if month > 1 else year - 1
        
        previous_month_earnings = db.query(func.sum(Payment.amount))\
                                 .filter(
                                     func.extract('year', Payment.date) == previous_month_year,
                                     func.extract('month', Payment.date) == previous_month
                                 )\
                                 .scalar() or 0
        
        # Calculate growth percentage
        growth_percentage = 0
        if previous_month_earnings > 0:
            growth_percentage = round(((current_month_earnings - previous_month_earnings) / previous_month_earnings) * 100)
        
        # Get monthly data for the last 7 months
        monthly_data = []
        for i in range(7):
            target_month = month - i
            target_year = year
            
            while target_month <= 0:
                target_month += 12
                target_year -= 1
                
            month_earnings = db.query(func.sum(Payment.amount))\
                            .filter(
                                func.extract('year', Payment.date) == target_year,
                                func.extract('month', Payment.date) == target_month
                            )\
                            .scalar() or 0
            
            monthly_data.insert(0, int(month_earnings))
        
        return {
            "monthlyEarnings": int(current_month_earnings),
            "growthPercentage": growth_percentage,
            "chart": {
                "type": "area",
                "series": monthly_data
            },
            "action": {
                "icon": "IconCurrencyDollar"
            }
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Returns profit by country statistics for dashboard.
# 
# Args:
#     db (Session): The database session.
# 
# Returns:
#     Dict: Profit by country statistics.
def get_profit_by_country_statistics(db: Session):
    try:
        from app.models.v1.payment import Payment
        from datetime import datetime, timedelta
        
        # Get current date and 6 months ago date
        now = datetime.now()
        six_months_ago = now - timedelta(days=180)
        
        # Get top countries by payment amount
        top_countries = db.query(
            CountryModel.name,
            func.sum(Payment.amount).label('total_amount')
        ).join(
            SchoolSiteModel,
            SchoolSiteModel.country_id == CountryModel.id
        ).join(
            FiliereSchoolSiteSessionModel,
            FiliereSchoolSiteSessionModel.school_site_id == SchoolSiteModel.id
        ).join(
            StudentFiliereModel,
            StudentFiliereModel.filiere_school_site_session_id == FiliereSchoolSiteSessionModel.id
        ).join(
            StudentModel,
            StudentFiliereModel.student_id == StudentModel.id
        ).join(
            Payment,
            Payment.student_id == StudentModel.id
        ).group_by(
            CountryModel.name
        ).order_by(
            func.sum(Payment.amount).desc()
        ).limit(5).all()
        
        # Get monthly profit for last 6 months
        monthly_profit = []
        categories = []
        
        for i in range(6):
            target_month = now.month - i
            target_year = now.year
            
            while target_month <= 0:
                target_month += 12
                target_year -= 1
            
            month_name = datetime(target_year, target_month, 1).strftime('%b')
            categories.insert(0, month_name)
            
            month_profit = db.query(func.sum(Payment.amount))\
                           .filter(
                               func.extract('year', Payment.date) == target_year,
                               func.extract('month', Payment.date) == target_month
                           )\
                           .scalar() or 0
            
            monthly_profit.insert(0, int(month_profit / 1000))  # Convert to thousands for better display
        
        return {
            "title": "Profit",
            "subtitle": "Based on countries",
            "countries": [
                {"name": country, "amount": int(amount)} for country, amount in top_countries
            ],
            "chart": {
                "type": "bar",
                "series": monthly_profit,
                "categories": categories
            }
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Returns school statistics for dashboard.
# 
# Args:
#     db (Session): The database session.
# 
# Returns:
#     Dict: School statistics.
def get_school_dashboard_statistics(db: Session):
    try:
        from datetime import datetime, timedelta
        
        # Get total number of schools
        total_schools = db.query(func.count(SchoolSiteModel.school_id.distinct())).scalar() or 0
        
        # Get number of schools from previous month
        now = datetime.now()
        one_month_ago = now - timedelta(days=30)
        
        previous_month_schools = db.query(func.count(SchoolSiteModel.school_id.distinct()))\
                                .filter(SchoolSiteModel.created_at < one_month_ago)\
                                .scalar() or 0
        
        # Calculate growth percentage
        growth_percentage = 0
        if previous_month_schools > 0:
            growth_percentage = round(((total_schools - previous_month_schools) / previous_month_schools) * 100)
        
        # Get monthly school counts for chart
        monthly_data = []
        for i in range(6):
            target_date = now - timedelta(days=30 * i)
            
            month_schools = db.query(func.count(SchoolSiteModel.id))\
                            .filter(SchoolSiteModel.created_at <= target_date)\
                            .scalar() or 0
            
            monthly_data.insert(0, month_schools)
        
        return {
            "label": "Schools",
            "count": total_schools,
            "growthPercentage": growth_percentage,
            "chart": {
                "type": "area",
                "series": monthly_data
            }
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Returns student statistics for dashboard.
# 
# Args:
#     db (Session): The database session.
# 
# Returns:
#     Dict: Student statistics.
def get_student_dashboard_statistics(db: Session):
    try:
        from datetime import datetime, timedelta
        
        # Get total number of students
        total_students = db.query(func.count(StudentModel.id)).scalar() or 0
        
        # Get number of students from previous month
        now = datetime.now()
        one_month_ago = now - timedelta(days=30)
        
        previous_month_students = db.query(func.count(StudentModel.id))\
                                 .filter(StudentModel.created_at < one_month_ago)\
                                 .scalar() or 0
        
        # Calculate growth percentage
        growth_percentage = 0
        if previous_month_students > 0:
            growth_percentage = round(((total_students - previous_month_students) / previous_month_students) * 100)
        
        # Get monthly student counts for chart
        monthly_data = []
        for i in range(9):
            target_date = now - timedelta(days=30 * i)
            previous_target_date = now - timedelta(days=30 * (i + 1))
            
            month_students = db.query(func.count(StudentModel.id))\
                             .filter(
                                 StudentModel.created_at <= target_date,
                                 StudentModel.created_at > previous_target_date
                             )\
                             .scalar() or 0
            
            monthly_data.insert(0, month_students)
        
        return {
            "label": "Students",
            "count": total_students,
            "growthPercentage": growth_percentage,
            "chart": {
                "type": "bar",
                "series": monthly_data
            }
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))


# Returns all dashboard statistics in one call.
# 
# Args:
#     db (Session): The database session.
# 
# Returns:
#     Dict: All dashboard statistics.
def get_all_dashboard_statistics(db: Session):
    try:
        return {
            "yearlyBreakup": get_yearly_breakup_statistics(db),
            "monthlyEarnings": get_monthly_earnings_statistics(db),
            "employeeSalary": get_profit_by_country_statistics(db),
            "customers": get_school_dashboard_statistics(db),
            "projects": get_student_dashboard_statistics(db)
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(e))
