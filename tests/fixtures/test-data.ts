export const testUsers = {
  ranger: {
    email: 'ranger@forestdept.gov.in',
    password: 'securePassword123',
    role: 'ranger'
  },
  community: {
    email: 'community@wildlife.org',
    password: 'communityPass456',
    role: 'community'
  },
  admin: {
    email: 'admin@forestdept.gov.in',
    password: 'adminSecure789',
    role: 'admin'
  }
};

export const testLocations = {
  bandipur: {
    name: 'Bandipur Tiger Reserve',
    coordinates: { lat: 11.6650, lng: 76.6200 },
    riskLevel: 'Medium'
  },
  mysore: {
    name: 'Mysore Highway',
    coordinates: { lat: 12.2958, lng: 76.6394 },
    riskLevel: 'High'
  },
  nagarhole: {
    name: 'Nagarhole National Park',
    coordinates: { lat: 12.0333, lng: 76.1167 },
    riskLevel: 'Low'
  }
};

export const testWildlifeData = {
  elephant: {
    species: 'Asian Elephant',
    count: 15,
    lastSeen: '2 hours ago',
    location: 'Bandipur Tiger Reserve'
  },
  tiger: {
    species: 'Bengal Tiger',
    count: 3,
    lastSeen: '1 day ago',
    location: 'Nagarhole National Park'
  },
  leopard: {
    species: 'Indian Leopard',
    count: 8,
    lastSeen: '30 minutes ago',
    location: 'Mysore Highway'
  }
};

export const testAlerts = {
  highRisk: {
    type: 'Wildlife Crossing',
    severity: 'High',
    location: 'Highway KM 45',
    timestamp: '2024-01-15T10:30:00Z',
    description: 'Elephant herd detected near highway'
  },
  mediumRisk: {
    type: 'Animal Movement',
    severity: 'Medium',
    location: 'Forest Edge',
    timestamp: '2024-01-15T09:15:00Z',
    description: 'Leopard spotted in residential area'
  },
  lowRisk: {
    type: 'Routine Check',
    severity: 'Low',
    location: 'Park Entrance',
    timestamp: '2024-01-15T08:00:00Z',
    description: 'Regular patrol completed'
  }
};

export const emergencyContacts = {
  hotline: '1800-XXX-WILD (9453)',
  forestDepartment: 'Karnataka Forest Department',
  reserve: 'Bandipur Tiger Reserve & Wildlife Sanctuary'
};
