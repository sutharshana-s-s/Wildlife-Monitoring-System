import { NextRequest, NextResponse } from 'next/server'

// For now, we'll proxy to the Python backend that has Supabase connectivity
// This avoids the need to duplicate the Supabase configuration in the frontend

export async function GET(request: NextRequest) {
  try {
    const { searchParams } = new URL(request.url)
    const bucket = searchParams.get('bucket') || 'audios'
    const species = searchParams.get('species')

    console.log(`[Audio API] Fetching from bucket: ${bucket}, scanning all folders and subfolders`)

    // Try to connect to the Python backend
    const backendUrl = process.env.BACKEND_URL || 'http://localhost:5000'
    
    try {
      // Updated to scan all folders and subfolders
      const backendResponse = await fetch(`${backendUrl}/api/audio-files?bucket=${bucket}&scan_all=true&species=${species || ''}`, {
        method: 'GET',
        headers: {
          'Content-Type': 'application/json',
        },
      })

      if (backendResponse.ok) {
        const data = await backendResponse.json()
        return NextResponse.json(data)
      } else {
        console.warn('[Audio API] Backend not available, using mock data')
      }
    } catch (backendError) {
      console.warn('[Audio API] Backend not available, using mock data:', backendError)
    }

    // Fallback to mock data that simulates all folders structure
    const mockAudioFiles = generateMockAudioFilesFromAllFolders(species)
    
    return NextResponse.json({
      audioFiles: mockAudioFiles,
      groupedBySpecies: groupBySpecies(mockAudioFiles),
      speciesFolders: extractSpeciesFolders(mockAudioFiles),
      totalFiles: mockAudioFiles.length,
      totalSpecies: new Set(mockAudioFiles.map((f: any) => f.species)).size,
      bucket,
      scanMode: 'all_folders',
      source: 'mock'
    })

  } catch (error) {
    console.error('[Audio API] Unexpected error:', error)
    return NextResponse.json(
      { error: 'Internal server error', details: error instanceof Error ? error.message : 'Unknown error' },
      { status: 500 }
    )
  }
}

// Mock data generation for development/demo purposes - simulates all folders
function generateMockAudioFilesFromAllFolders(speciesFilter?: string | null): any[] {
  const mockFoldersStructure = [
    {
      folder: 'birds',
      subfolders: ['hawks', 'eagles', 'owls', 'songbirds'],
      species: [
        { name: 'Red-tailed Hawk', scientificName: 'Buteo jamaicensis', clips: ['territorial_call', 'alarm_screech', 'mating_cry'] },
        { name: 'Bald Eagle', scientificName: 'Haliaeetus leucocephalus', clips: ['piercing_call', 'warning_cry'] },
        { name: 'Great Horned Owl', scientificName: 'Bubo virginianus', clips: ['deep_hoot', 'territorial_call', 'alarm_hoot'] },
        { name: 'American Robin', scientificName: 'Turdus migratorius', clips: ['dawn_song', 'contact_call'] }
      ]
    },
    {
      folder: 'mammals',
      subfolders: ['large_mammals', 'small_mammals', 'carnivores'],
      species: [
        { name: 'Bengal Tiger', scientificName: 'Panthera tigris tigris', clips: ['territorial_roar', 'mating_call', 'warning_growl', 'friendly_chuff'] },
        { name: 'Asian Elephant', scientificName: 'Elephas maximus', clips: ['alarm_trumpet', 'communication_rumble', 'charge_warning', 'contact_call'] },
        { name: 'Red Fox', scientificName: 'Vulpes vulpes', clips: ['bark', 'scream', 'warning_call'] },
        { name: 'Gray Wolf', scientificName: 'Canis lupus', clips: ['howl', 'bark', 'growl', 'whine'] }
      ]
    },
    {
      folder: 'reptiles',
      subfolders: ['snakes', 'lizards'],
      species: [
        { name: 'Indian Cobra', scientificName: 'Naja naja', clips: ['hiss', 'warning_hiss'] },
        { name: 'Monitor Lizard', scientificName: 'Varanus bengalensis', clips: ['hiss', 'grunt'] }
      ]
    },
    {
      folder: 'insects',
      subfolders: ['beetles', 'crickets', 'cicadas'],
      species: [
        { name: 'House Cricket', scientificName: 'Acheta domesticus', clips: ['chirp', 'mating_song'] },
        { name: 'Cicada', scientificName: 'Magicicada septendecim', clips: ['loud_buzz', 'mating_call'] }
      ]
    },
    {
      folder: 'marine',
      subfolders: ['whales', 'dolphins', 'seals'],
      species: [
        { name: 'Humpback Whale', scientificName: 'Megaptera novaeangliae', clips: ['song', 'breach_sound', 'feeding_call'] },
        { name: 'Bottlenose Dolphin', scientificName: 'Tursiops truncatus', clips: ['click', 'whistle', 'burst_pulse'] }
      ]
    }
  ]

  const audioFiles: any[] = []
  let fileId = 0
  
  mockFoldersStructure.forEach((category) => {
    category.species.forEach((species) => {
      if (speciesFilter && !species.name.toLowerCase().includes(speciesFilter.toLowerCase())) {
        return
      }

      species.clips.forEach((clipName) => {
        const subfolder = category.subfolders[Math.floor(Math.random() * category.subfolders.length)]
        const emotion = ['Calm', 'Alert', 'Aggressive', 'Distressed'][Math.floor(Math.random() * 4)]
        
        audioFiles.push({
          id: `audio-${fileId++}`,
          name: `${clipName}.wav`,
          displayName: clipName.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()),
          species: species.name,
          scientificName: species.scientificName,
          category: category.folder,
          subfolder: subfolder,
          path: `${category.folder}/${subfolder}/${species.name.replace(/\s+/g, '_').toLowerCase()}/${clipName}.wav`,
          url: `/mock-audio/${category.folder}/${subfolder}/${species.name.replace(/\s+/g, '-').toLowerCase()}/${clipName}.wav`,
          size: Math.floor(Math.random() * 5000000 + 1000000), // 1-6MB
          updatedAt: new Date(Date.now() - Math.random() * 30 * 24 * 60 * 60 * 1000).toISOString(),
          type: 'audio',
          format: 'wav',
          duration: generateMockDuration(),
          confidence: Math.floor(Math.random() * 30 + 70), // 70-99%
          emotion: emotion,
          frequency: generateMockFrequency(),
          decibel: generateMockDecibel(),
          location: `${category.folder.charAt(0).toUpperCase() + category.folder.slice(1)} Research Area ${Math.floor(Math.random() * 10 + 1)}`,
          timestamp: new Date(Date.now() - Math.random() * 7 * 24 * 60 * 60 * 1000)
        })
      })
    })
  })

  return audioFiles
}

function groupBySpecies(audioFiles: any[]): Record<string, any[]> {
  return audioFiles.reduce((acc, file) => {
    const speciesName = file.species || 'Unknown'
    if (!acc[speciesName]) {
      acc[speciesName] = []
    }
    acc[speciesName].push(file)
    return acc
  }, {} as Record<string, any[]>)
}

function extractSpeciesFolders(audioFiles: any[]): any[] {
  const species = new Set(audioFiles.map((f: any) => f.species))
  return Array.from(species).map(speciesName => {
    const speciesFiles = audioFiles.filter((f: any) => f.species === speciesName)
    const firstFile = speciesFiles[0]
    return {
      name: speciesName,
      type: 'folder',
      category: firstFile?.category || 'unknown',
      subfolder: firstFile?.subfolder || 'unknown',
      path: firstFile?.path.split('/').slice(0, -1).join('/') || `${firstFile?.category}/${firstFile?.subfolder}/${speciesName?.replace(/\s+/g, '_').toLowerCase()}`,
      fileCount: speciesFiles.length
    }
  })
}

// Helper functions
function generateMockDuration(): string {
  return `${(Math.random() * 4 + 1).toFixed(1)}s`
}

function generateMockFrequency(): string {
  const low = Math.floor(Math.random() * 500 + 50)
  const high = Math.floor(Math.random() * 2000 + low)
  return `${low}-${high} Hz`
}

function generateMockDecibel(): string {
  return `${Math.floor(Math.random() * 40 + 60)} dB`
}