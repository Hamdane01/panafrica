"""
Favorite Filter Schemas

This module defines the data models for favorite filters, including:
- Base model with common fields
- Create model for creating new filters
- Update model for modifying existing filters
- Response model for API responses
- Custom exceptions for filter-related errors
"""

from pydantic import BaseModel, Field, field_validator, model_validator
from typing import Dict, Any, List, Optional, Union
from enum import Enum, auto
from datetime import datetime


class SchoolType(str, Enum):
    """Enumeration for school types"""
    PRIVATE = "Private"
    PUBLIC = "Public"


class TrainingType(str, Enum):
    """Enumeration for training types"""
    IN_PERSON = "In-person"
    REMOTE = "Remote"


class SortOrder(str, Enum):
    """Enumeration for sort order options"""
    ASCENDING = "asc"
    DESCENDING = "desc"


class SortBy(str, Enum):
    """Enumeration for sort by fields"""
    CREATION_DATE = "creation_date"
    NAME = "name"
    TYPE = "type"
    COUNTRY = "country"
    CITY = "city"
    FILIERE = "filiere"
    TRAINING_TYPE = "training_type"
    FORMATION_DURATION = "formation_duration"
    DOMAIN = "domain"
    TRAINING_LEVEL = "training_level"
    PRICE = "price"
    RATING = "rating"


class FilterError(Exception):
    """Base exception for all filter-related errors."""
    pass


class FilterNameError(FilterError):
    """Exception raised for errors in the filter name."""
    pass


class FilterDataError(FilterError):
    """Exception raised for errors in the filter data."""
    pass


class DuplicateFilterError(FilterError):
    """Exception raised when attempting to create a duplicate filter."""
    pass


class FavoriteFilterBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=100, description="Name of the favorite filter")
    filter_data: Dict[str, Any] = Field(default_factory=dict, description="Filter criteria and parameters - can be empty")

    @field_validator('name')
    def validate_name(cls, v):
        if not v.strip():
            raise FilterNameError("Filter name cannot be empty")
        if len(v) < 3:
            raise FilterNameError("Filter name must be at least 3 characters long")
        return v

    @model_validator(mode='after')
    def validate_filter_data(self):
        filter_data = self.filter_data
        if filter_data is None:
            raise FilterDataError("Filter data cannot be None, but can be an empty dict")
        
        # Empty filter data is allowed - it means "no filters applied"
        if not filter_data:
            return self
            
        # Validate specific fields if they are present
        if 'type' in filter_data and filter_data['type'] is not None:
            try:
                if not isinstance(filter_data['type'], str):
                    raise ValueError()
                SchoolType(filter_data['type'])
            except ValueError:
                raise FilterDataError(f"Type must be one of: {', '.join([t.value for t in SchoolType])}, or null (for All)")
            
        if 'training_type' in filter_data and filter_data['training_type'] is not None:
            try:
                if not isinstance(filter_data['training_type'], str):
                    raise ValueError()
                TrainingType(filter_data['training_type'])
            except ValueError:
                raise FilterDataError(f"Training type must be one of: {', '.join([t.value for t in TrainingType])}, or null (for All)")
            
        if 'formation_duration' in filter_data and filter_data['formation_duration'] is not None:
            duration = filter_data['formation_duration']
            if not isinstance(duration, int) or duration < 1 or duration > 7:
                raise FilterDataError("Formation duration must be an integer between 1 and 7, or null (for All)")
                
        if 'training_level_id' in filter_data and filter_data['training_level_id'] is not None:
            training_level = filter_data['training_level_id']
            if not isinstance(training_level, int):
                raise FilterDataError("Training level ID must be an integer, or null (for All)")
                
        if 'sortOrder' in filter_data and filter_data['sortOrder'] is not None:
            try:
                if not isinstance(filter_data['sortOrder'], str):
                    raise ValueError()
                SortOrder(filter_data['sortOrder'])
            except ValueError:
                raise FilterDataError(f"Sort order must be one of: {', '.join([o.value for o in SortOrder])}")
            
        if 'sortBy' in filter_data and filter_data['sortBy'] is not None:
            try:
                if not isinstance(filter_data['sortBy'], str):
                    raise ValueError()
                SortBy(filter_data['sortBy'])
            except ValueError:
                raise FilterDataError(f"sortBy must be one of: {', '.join([f.value for f in SortBy])}")
            
        if 'price' in filter_data and filter_data['price'] is not None:
            price_range = filter_data['price']
            if not isinstance(price_range, list) or len(price_range) != 2:
                raise FilterDataError("Price must be a list with min and max values")
            # Allow special case [0, 0]
            if not all(isinstance(p, int) for p in price_range):
                raise FilterDataError("Price values must be integers")
            if price_range[0] > price_range[1] and not (price_range[0] == 0 and price_range[1] == 0):
                raise FilterDataError("Minimum price cannot be greater than maximum price")
            if price_range[0] < 0 or price_range[1] > 50000:
                raise FilterDataError("Price range must be between 0 and 50000")
                
        # Validate array fields to ensure they contain only integers
        array_fields = ['country_ids', 'city_ids', 'filiere_ids', 'domain_ids', 'min_education_level_ids']
        for field in array_fields:
            if field in filter_data and filter_data[field] is not None:
                if not isinstance(filter_data[field], list):
                    raise FilterDataError(f"{field} must be an array of integers")
                if not all(isinstance(item, int) for item in filter_data[field]):
                    raise FilterDataError(f"All items in {field} must be integers")
                
        return self


class FavoriteFilterCreate(FavoriteFilterBase):
    """Schema for creating a new favorite filter."""
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "My School Filter",
                "filter_data": {
                    "type": SchoolType.PRIVATE.value,
                    "country_ids": [1, 2],
                    "city_ids": [2, 4],
                    "filiere_ids": [],
                    "training_type": TrainingType.IN_PERSON.value,
                    "formation_duration": 3,
                    "domain_ids": [],
                    "training_level_id": 0,
                    "min_education_level_ids": [],
                    "price": [0, 10000],
                    "sortBy": SortBy.NAME.value,
                    "sortOrder": SortOrder.DESCENDING.value
                }
            },
            "example_with_nulls": {
                "name": "Minimal Filter",
                "filter_data": {
                    "type": None,
                    "country_ids": [],
                    "city_ids": [],
                    "filiere_ids": [],
                    "training_type": None,
                    "formation_duration": None,
                    "domain_ids": [],
                    "training_level_id": 1,
                    "min_education_level_ids": [],
                    "price": [0, 0],
                    "sortBy": SortBy.CITY.value,
                    "sortOrder": SortOrder.ASCENDING.value
                }
            }
        }
    }


class FavoriteFilterUpdate(BaseModel):
    """Schema for updating an existing favorite filter."""
    name: Optional[str] = Field(None, min_length=1, max_length=100, description="New name for the filter")
    filter_data: Optional[Dict[str, Any]] = Field(None, description="Updated filter criteria - can be empty dict")

    @field_validator('name')
    def validate_name(cls, v):
        if v is not None and not v.strip():
            raise FilterNameError("Filter name cannot be empty")
        if v is not None and len(v) < 3:
            raise FilterNameError("Filter name must be at least 3 characters long")
        return v
    
    @model_validator(mode='after')
    def check_at_least_one_field(self):
        if not self.name and not self.filter_data:
            raise FilterError("At least one field must be provided for update")
        
        # Apply same validation as in base model if filter_data is provided
        filter_data = self.filter_data
        if filter_data is not None:
            # Validation for filter_data - similar to FavoriteFilterBase
            if 'type' in filter_data and filter_data['type'] is not None:
                try:
                    if not isinstance(filter_data['type'], str):
                        raise ValueError()
                    SchoolType(filter_data['type'])
                except ValueError:
                    raise FilterDataError(f"Type must be one of: {', '.join([t.value for t in SchoolType])}, or null (for All)")
                
            if 'training_type' in filter_data and filter_data['training_type'] is not None:
                try:
                    if not isinstance(filter_data['training_type'], str):
                        raise ValueError()
                    TrainingType(filter_data['training_type'])
                except ValueError:
                    raise FilterDataError(f"Training type must be one of: {', '.join([t.value for t in TrainingType])}, or null (for All)")
                
            if 'formation_duration' in filter_data and filter_data['formation_duration'] is not None:
                duration = filter_data['formation_duration']
                if not isinstance(duration, int) or duration < 1 or duration > 7:
                    raise FilterDataError("Formation duration must be an integer between 1 and 7, or null (for All)")
                    
            if 'training_level_id' in filter_data and filter_data['training_level_id'] is not None:
                training_level = filter_data['training_level_id']
                if not isinstance(training_level, int):
                    raise FilterDataError("Training level ID must be an integer, or null (for All)")
                    
            if 'sortOrder' in filter_data and filter_data['sortOrder'] is not None:
                try:
                    if not isinstance(filter_data['sortOrder'], str):
                        raise ValueError()
                    SortOrder(filter_data['sortOrder'])
                except ValueError:
                    raise FilterDataError(f"Sort order must be one of: {', '.join([o.value for o in SortOrder])}")
                
            if 'sortBy' in filter_data and filter_data['sortBy'] is not None:
                try:
                    if not isinstance(filter_data['sortBy'], str):
                        raise ValueError()
                    SortBy(filter_data['sortBy'])
                except ValueError:
                    raise FilterDataError(f"sortBy must be one of: {', '.join([f.value for f in SortBy])}")
                
            if 'price' in filter_data and filter_data['price'] is not None:
                price_range = filter_data['price']
                if not isinstance(price_range, list) or len(price_range) != 2:
                    raise FilterDataError("Price must be a list with min and max values")
                # Allow special case [0, 0]
                if not all(isinstance(p, int) for p in price_range):
                    raise FilterDataError("Price values must be integers")
                if price_range[0] > price_range[1] and not (price_range[0] == 0 and price_range[1] == 0):
                    raise FilterDataError("Minimum price cannot be greater than maximum price")
                if price_range[0] < 0 or price_range[1] > 50000:
                    raise FilterDataError("Price range must be between 0 and 50000")
                    
            # Validate array fields to ensure they contain only integers
            array_fields = ['country_ids', 'city_ids', 'filiere_ids', 'domain_ids', 'min_education_level_ids']
            for field in array_fields:
                if field in filter_data and filter_data[field] is not None:
                    if not isinstance(filter_data[field], list):
                        raise FilterDataError(f"{field} must be an array of integers")
                    if not all(isinstance(item, int) for item in filter_data[field]):
                        raise FilterDataError(f"All items in {field} must be integers")
                    
        return self
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Updated School Filter",
                "filter_data": {
                    "type": SchoolType.PUBLIC.value,
                    "country_ids": [3, 5],
                    "city_ids": [8, 12],
                    "filiere_ids": [2, 3],
                    "training_type": TrainingType.REMOTE.value,
                    "formation_duration": 4,
                    "domain_ids": [1, 5],
                    "training_level_id": 2,
                    "min_education_level_ids": [3],
                    "price": [5000, 15000],
                    "sortBy": SortBy.RATING.value,
                    "sortOrder": SortOrder.ASCENDING.value
                }
            }
        }
    }


class FavoriteFilterResponse(BaseModel):
    """Schema for filter response with filter details and metadata."""
    id: int
    name: str
    filter_data: Dict[str, Any]
    student_id: int  # Ajout du champ student_id
    created_at: Optional[datetime] = None  # Changé de str à datetime
    updated_at: Optional[datetime] = None  # Changé de str à datetime
    
    model_config = {
        "from_attributes": True,
        "json_encoders": {
            # Optionnel: personnaliser la sérialisation des objets datetime
            datetime: lambda dt: dt.isoformat() if dt else None
        }
    }