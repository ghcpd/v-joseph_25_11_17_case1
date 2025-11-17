"""
Data models and validation for inventory items.
"""
import uuid
from datetime import datetime
from typing import Optional, Dict, Any
from dataclasses import dataclass, asdict

@dataclass
class Item:
    """Inventory item data model."""
    name: str
    quantity: int
    location: str
    sku: str
    id: Optional[str] = None
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    
    def __post_init__(self):
        """Initialize defaults for ID and timestamps."""
        if self.id is None:
            self.id = str(uuid.uuid4())
        
        now = datetime.utcnow().isoformat() + 'Z'
        if self.created_at is None:
            self.created_at = now
        if self.updated_at is None:
            self.updated_at = now
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return asdict(self)
    
    @staticmethod
    def from_dict(data: Dict[str, Any]) -> 'Item':
        """Create Item from dictionary."""
        return Item(
            name=data.get('name'),
            quantity=data.get('quantity'),
            location=data.get('location'),
            sku=data.get('sku'),
            id=data.get('id'),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at')
        )
