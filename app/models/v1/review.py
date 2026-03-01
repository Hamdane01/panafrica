# app/models/v1/review.py
from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey, func, Enum as SqlEnum
from sqlalchemy.sql import func as sql_func
from sqlalchemy.orm import relationship
from sqlalchemy.ext.hybrid import hybrid_property
from datetime import datetime
from enum import Enum
from app.utils.database import Base


class ReviewStatus(str, Enum):
    """Énumération des statuts possibles pour les avis"""
    NEW = "new"                    # Nouvel avis soumis
    PENDING = "pending"            # En cours de révision  
    APPROVED = "approved"          # Approuvé (prêt à publier)
    REJECTED = "rejected"          # Rejeté
    PUBLISHED = "published"        # Publié (visible sur le site vitrine)
    HIDDEN = "hidden"              # Masqué temporairement
    ARCHIVED = "archived"          # Archivé


class Review(Base):
    """
    Modèle pour les avis clients avec workflow d'approbation
    """
    __tablename__ = "reviews"

    # Identifiant unique
    id = Column(Integer, primary_key=True, index=True)
    
    # Informations de base de l'avis
    name = Column(String(100), nullable=False, doc="Nom de la personne qui laisse l'avis")
    email = Column(String(255), nullable=True, doc="Email de la personne (optionnel)")
    rating = Column(Integer, nullable=False, doc="Note de 1 à 5 étoiles")
    comment = Column(Text, nullable=False, doc="Commentaire de l'avis")
    program = Column(String(100), nullable=True, doc="Programme ou service évalué (optionnel)")
    
    # Statut et workflow d'approbation
    status = Column(
        SqlEnum(ReviewStatus), 
        nullable=False, 
        default=ReviewStatus.NEW,
        doc="Statut actuel de l'avis dans le workflow d'approbation"
    )
    rejection_reason = Column(Text, nullable=True, doc="Raison du rejet si applicable")
    
    # Métadonnées de modération
    reviewed_by_id = Column(Integer, ForeignKey("users.id"), nullable=True, doc="ID de l'utilisateur qui a modéré")
    reviewed_at = Column(DateTime, nullable=True, doc="Date et heure de la modération")
    updated_by_id = Column(Integer, ForeignKey("users.id"), nullable=True, doc="ID de l'utilisateur qui a fait la dernière modification")
    published_at = Column(DateTime, nullable=True, doc="Date et heure de publication")
    archived_at = Column(DateTime, nullable=True, doc="Date et heure d'archivage")
    
    # Métadonnées techniques
    ip_address = Column(String(45), nullable=True, doc="Adresse IP du soumissionnaire")
    user_agent = Column(String(500), nullable=True, doc="User agent du navigateur")
    
    # Flags additionnels
    is_verified = Column(Boolean, default=False, doc="Indique si l'avis a été vérifié")
    is_featured = Column(Boolean, default=False, doc="Indique si l'avis est mis en avant")
    is_active = Column(Boolean, default=True, doc="Indique si l'avis est actif")
    
    # Timestamps automatiques
    created_at = Column(DateTime, default=datetime.utcnow, doc="Date de création")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, doc="Date de dernière mise à jour")
    
    # Relations
    reviewed_by = relationship("User", foreign_keys=[reviewed_by_id], doc="Utilisateur qui a modéré l'avis")
    updated_by = relationship("User", foreign_keys=[updated_by_id], doc="Utilisateur qui a fait la dernière modification")
    
    # Propriétés hybrides pour les requêtes
    @hybrid_property
    def is_displayable(self):
        """Indique si l'avis peut être affiché publiquement"""
        return self.status == ReviewStatus.PUBLISHED and self.is_active
    
    @is_displayable.expression
    def is_displayable(cls):
        return (cls.status == ReviewStatus.PUBLISHED) & (cls.is_active == True)
    
    @hybrid_property
    def awaiting_moderation(self):
        """Indique si l'avis attend une modération"""
        return self.status in [ReviewStatus.NEW, ReviewStatus.PENDING]
    
    @awaiting_moderation.expression
    def awaiting_moderation(cls):
        return cls.status.in_([ReviewStatus.NEW, ReviewStatus.PENDING])
    
    @hybrid_property
    def is_moderated(self):
        """Indique si l'avis a été modéré"""
        return self.status in [ReviewStatus.APPROVED, ReviewStatus.REJECTED, ReviewStatus.PUBLISHED, ReviewStatus.HIDDEN]
    
    @is_moderated.expression
    def is_moderated(cls):
        return cls.status.in_([ReviewStatus.APPROVED, ReviewStatus.REJECTED, ReviewStatus.PUBLISHED, ReviewStatus.HIDDEN])
    
    # Méthodes utilitaires
    def can_be_approved(self) -> bool:
        """Vérifie si l'avis peut être approuvé"""
        return self.status in [ReviewStatus.NEW, ReviewStatus.PENDING]
    
    def can_be_rejected(self) -> bool:
        """Vérifie si l'avis peut être rejeté"""
        return self.status in [ReviewStatus.NEW, ReviewStatus.PENDING, ReviewStatus.APPROVED]
    
    def can_be_published(self) -> bool:
        """Vérifie si l'avis peut être publié"""
        return self.status == ReviewStatus.APPROVED
    
    def can_be_hidden(self) -> bool:
        """Vérifie si l'avis peut être masqué"""
        return self.status == ReviewStatus.PUBLISHED
    
    def approve(self, reviewed_by_id: int = None):
        """Approuve l'avis"""
        if not self.can_be_approved():
            raise ValueError(f"Cannot approve review with status {self.status}")
        
        self.status = ReviewStatus.APPROVED
        self.reviewed_by_id = reviewed_by_id
        self.reviewed_at = datetime.utcnow()
        self.rejection_reason = None
    
    def reject(self, reason: str = None, reviewed_by_id: int = None):
        """Rejette l'avis"""
        if not self.can_be_rejected():
            raise ValueError(f"Cannot reject review with status {self.status}")
        
        self.status = ReviewStatus.REJECTED
        self.reviewed_by_id = reviewed_by_id
        self.reviewed_at = datetime.utcnow()
        self.rejection_reason = reason
        self.published_at = None
    
    def publish(self):
        """Publie l'avis"""
        if not self.can_be_published():
            raise ValueError(f"Cannot publish review with status {self.status}")
        
        self.status = ReviewStatus.PUBLISHED
        self.published_at = datetime.utcnow()
    
    def hide(self):
        """Masque l'avis"""
        if not self.can_be_hidden():
            raise ValueError(f"Cannot hide review with status {self.status}")
        
        self.status = ReviewStatus.HIDDEN
    
    def archive(self):
        """Archive l'avis"""
        self.status = ReviewStatus.ARCHIVED
        self.archived_at = datetime.utcnow()
        self.is_active = False
    
    def mark_as_pending(self, reviewed_by_id: int = None):
        """Marque l'avis comme en cours de révision"""
        if self.status != ReviewStatus.NEW:
            raise ValueError(f"Cannot mark as pending review with status {self.status}")
        
        self.status = ReviewStatus.PENDING
        self.reviewed_by_id = reviewed_by_id
        self.reviewed_at = datetime.utcnow()
    
    @property
    def stars_display(self) -> str:
        """Retourne l'affichage des étoiles"""
        return '★' * self.rating + '☆' * (5 - self.rating)
    
    @property
    def short_comment(self, limit: int = 100) -> str:
        """Retourne une version tronquée du commentaire"""
        if len(self.comment) <= limit:
            return self.comment
        return f"{self.comment[:limit]}..."
    
    @property
    def display_name(self) -> str:
        """Retourne le nom d'affichage"""
        return self.name if self.name else "Utilisateur anonyme"
    

    
    def __repr__(self):
        return f"<Review(id={self.id}, name='{self.name}', rating={self.rating}, status='{self.status}')>"