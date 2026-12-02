#!/usr/bin/env python3
"""Generate unique 32x32 1-bit monochrome icons for Shelf and App Store.

Outputs:
  src/apps_local/ui/AppCatalogIcons.h

Renders 24x24 SVG elements using pure Pillow + xml.etree + math (zero native
cairo/rsvg DLL dependencies) on an 8x supersampled canvas (192x192) then
downsamples and packs into FreeInkUI Mask1 (MSB-first, 1=white, 0=black ink).
"""
from __future__ import annotations

import hashlib
import math
import re
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
OUT_HEADER = ROOT / "src/apps_local/ui/AppCatalogIcons.h"

# Stroke-heavy 24x24 SVGs tuned for crisp 1-bpp thresholded 32x32 rasterization.
SVG_ICONS: dict[str, str] = {
    # --- kGames (8 replacements / missing) ---
    "Dice32": """
      <polygon points="12,2.5 21,7.5 21,16.5 12,21.5 3,16.5 3,7.5" fill="none" stroke="black" stroke-width="2" stroke-linejoin="round"/>
      <polyline points="3,7.5 12,12.5 21,7.5" fill="none" stroke="black" stroke-width="1.8" stroke-linejoin="round"/>
      <line x1="12" y1="12.5" x2="12" y2="21.5" stroke="black" stroke-width="1.8"/>
      <circle cx="12" cy="7.5" r="1.4" fill="black"/>
      <circle cx="6.5" cy="11.8" r="1.2" fill="black"/>
      <circle cx="8.8" cy="15.8" r="1.2" fill="black"/>
      <circle cx="15" cy="13.2" r="1.1" fill="black"/>
      <circle cx="16.5" cy="15.2" r="1.1" fill="black"/>
      <circle cx="18" cy="17.2" r="1.1" fill="black"/>
    """,
    "CastleDuel32": """
      <path d="M3 20V8h3V5h2.5v3h2.5V5H13.5v3H16v12H3z" fill="none" stroke="black" stroke-width="2" stroke-linejoin="round"/>
      <line x1="2" y1="20" x2="22" y2="20" stroke="black" stroke-width="2" stroke-linecap="round"/>
      <rect x="7.5" y="13" width="3" height="7" fill="black"/>
      <polygon points="15.5,14.5 21.5,10.5 20,8 14,12" fill="black"/>
      <circle cx="21" cy="5.5" r="1.5" fill="black"/>
    """,
    "StickyLotus32": """
      <path d="M12 3.5c2.6 3.2 3.2 6.8 0 11.5-3.2-4.7-2.6-8.3 0-11.5z" fill="none" stroke="black" stroke-width="2" stroke-linejoin="round"/>
      <path d="M12 15c-4.5-1.5-7.5-4.5-7.5-8.5 3.6.5 6 2.8 7.5 8.5z" fill="none" stroke="black" stroke-width="2" stroke-linejoin="round"/>
      <path d="M12 15c4.5-1.5 7.5-4.5 7.5-8.5-3.6.5-6 2.8-7.5 8.5z" fill="none" stroke="black" stroke-width="2" stroke-linejoin="round"/>
      <path d="M12 15.5c-5 1.2-8.5-.3-9.5-3.8 3.2-.6 6.2.5 9.5 3.8z" fill="black"/>
      <path d="M12 15.5c5 1.2 8.5-.3 9.5-3.8-3.2-.6-6.2.5-9.5 3.8z" fill="black"/>
      <line x1="7" y1="19.5" x2="17" y2="19.5" stroke="black" stroke-width="2" stroke-linecap="round"/>
      <line x1="9.5" y1="22" x2="14.5" y2="22" stroke="black" stroke-width="2" stroke-linecap="round"/>
    """,
    "Blackjack32": """
      <g transform="rotate(-10 8 13)">
        <rect x="3" y="5" width="11" height="15.5" rx="2" fill="white" stroke="black" stroke-width="2"/>
      </g>
      <rect x="9" y="3.5" width="12" height="16.5" rx="2" fill="white" stroke="black" stroke-width="2"/>
      <path d="M10.8 10.5c0-1.4 1.1-2.2 2.2-2.2 1.2 0 2.1.8 2.1 2 0 1.4-2 2.4-4.2 4.3h4.3" fill="none" stroke="black" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
      <polyline points="17.2,10 18.7,8.4 18.7,14.8" fill="none" stroke="black" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
    """,
    "Hanoi32": """
      <line x1="2" y1="21" x2="22" y2="21" stroke="black" stroke-width="2" stroke-linecap="round"/>
      <line x1="6.5" y1="5" x2="6.5" y2="21" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
      <line x1="12.5" y1="5" x2="12.5" y2="21" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
      <line x1="18.5" y1="5" x2="18.5" y2="21" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
      <line x1="3" y1="18" x2="10" y2="18" stroke="black" stroke-width="2.2" stroke-linecap="round"/>
      <line x1="3.8" y1="14" x2="9.2" y2="14" stroke="black" stroke-width="2.2" stroke-linecap="round"/>
      <line x1="4.7" y1="10" x2="8.3" y2="10" stroke="black" stroke-width="2.2" stroke-linecap="round"/>
      <line x1="15.5" y1="18" x2="21.5" y2="18" stroke="black" stroke-width="2.2" stroke-linecap="round"/>
    """,
    "Memory32": """
      <rect x="2.5" y="2.5" width="8.5" height="8.5" rx="1.5" fill="black"/>
      <rect x="13" y="2.5" width="8.5" height="8.5" rx="1.5" fill="none" stroke="black" stroke-width="2"/>
      <rect x="2.5" y="13" width="8.5" height="8.5" rx="1.5" fill="none" stroke="black" stroke-width="2"/>
      <rect x="13" y="13" width="8.5" height="8.5" rx="1.5" fill="black"/>
      <polygon points="6.75,4.2 9.2,6.75 6.75,9.3 4.3,6.75" fill="white"/>
      <polygon points="17.25,14.7 19.7,17.25 17.25,19.8 14.8,17.25" fill="white"/>
    """,
    "Codebreaker32": """
      <rect x="3" y="10.5" width="18" height="10.5" rx="2.2" fill="none" stroke="black" stroke-width="2"/>
      <path d="M7.5 10.5V7a4.5 4.5 0 0 1 9 0v3.5" fill="none" stroke="black" stroke-width="2" stroke-linecap="round"/>
      <circle cx="7.2" cy="15.8" r="1.4" fill="black"/>
      <circle cx="12" cy="15.8" r="1.4" fill="none" stroke="black" stroke-width="1.6"/>
      <circle cx="16.8" cy="15.8" r="1.4" fill="black"/>
    """,
    "HiLo32": """
      <rect x="4" y="2.5" width="16" height="19" rx="2.2" fill="none" stroke="black" stroke-width="2"/>
      <polygon points="12,5.5 16.5,10.5 7.5,10.5" fill="black"/>
      <line x1="7" y1="12" x2="17" y2="12" stroke="black" stroke-width="1.6" stroke-linecap="round"/>
      <polygon points="12,18.5 16.5,13.5 7.5,13.5" fill="black"/>
    """,

    # --- kApps (16 additions/dedupes) ---
    "Words32": """
      <path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20" fill="none" stroke="black" stroke-width="2" stroke-linejoin="round"/>
      <polyline points="9.5,13 12.2,6 15,13" fill="none" stroke="black" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>
      <line x1="10.4" y1="11" x2="14.1" y2="11" stroke="black" stroke-width="1.9" stroke-linecap="round"/>
    """,
    "PocketBgg32": """
      <polygon points="12,2.5 20.5,7.2 20.5,16.8 12,21.5 3.5,16.8 3.5,7.2" fill="none" stroke="black" stroke-width="2" stroke-linejoin="round"/>
      <circle cx="12" cy="8" r="2.2" fill="black"/>
      <path d="M7.5 17.2l1.8-5.2-2.2-1.5 1.4-1.5 3.5 1.4 3.5-1.4 1.4 1.5-2.2 1.5 1.8 5.2H13.5l-1.5-2.2-1.5 2.2H7.5z" fill="black"/>
    """,
    "ToyboxTools32": """
      <circle cx="12" cy="13.5" r="8" fill="none" stroke="black" stroke-width="2"/>
      <line x1="12" y1="5.5" x2="12" y2="21.5" stroke="black" stroke-width="1.5"/>
      <line x1="4" y1="13.5" x2="20" y2="13.5" stroke="black" stroke-width="1.5"/>
      <line x1="6.3" y1="7.8" x2="17.7" y2="19.2" stroke="black" stroke-width="1.5"/>
      <line x1="17.7" y1="7.8" x2="6.3" y2="19.2" stroke="black" stroke-width="1.5"/>
      <circle cx="12" cy="13.5" r="2.3" fill="black"/>
      <polygon points="12,5 9.5,1.5 14.5,1.5" fill="black"/>
    """,
    "Handwriting32": """
      <polygon points="17.5,3.5 20.5,6.5 11,16 7,17 8,13" fill="none" stroke="black" stroke-width="2" stroke-linejoin="round"/>
      <line x1="15" y1="6" x2="18" y2="9" stroke="black" stroke-width="1.8"/>
      <path d="M3 20c2.5-2.5 4.5-2.5 6.5 0s4 2.5 6.5 0 3.5-1.5 5 0" fill="none" stroke="black" stroke-width="2" stroke-linecap="round"/>
    """,
    "Pregnancy32": """
      <path d="M12 21S4 15.5 4 9.2A4.5 4.5 0 0 1 12 6.5a4.5 4.5 0 0 1 8 2.7C20 15.5 12 21 12 21z" fill="none" stroke="black" stroke-width="2" stroke-linejoin="round"/>
      <circle cx="12" cy="10.2" r="2" fill="black"/>
      <path d="M9.2 15.6c.4-1.8 1.5-2.6 2.8-2.6s2.4.8 2.8 2.6z" fill="black"/>
    """,
    "Inksalah32": """
      <line x1="12" y1="2.2" x2="12" y2="5.2" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
      <path d="M5 13c0-4 3-6.5 7-8 4 1.5 7 4 7 8H5z" fill="none" stroke="black" stroke-width="2" stroke-linejoin="round"/>
      <rect x="4" y="13" width="16" height="8.5" rx="1" fill="none" stroke="black" stroke-width="2"/>
      <path d="M9.8 21.5v-4.2a2.2 2.2 0 0 1 4.4 0v4.2z" fill="black"/>
    """,
    "BookOfAnswers32": """
      <path d="M4 19.5v-15A2.5 2.5 0 0 1 6.5 2H20v20H6.5a2.5 2.5 0 0 1 0-5H20" fill="none" stroke="black" stroke-width="2" stroke-linejoin="round"/>
      <path d="M10.2 7.5a2.3 2.3 0 0 1 4.3 1.1c0 1.5-2.3 2-2.3 3.4" fill="none" stroke="black" stroke-width="2" stroke-linecap="round"/>
      <circle cx="12.2" cy="14.7" r="1.2" fill="black"/>
    """,
    "RxNudge32": """
      <g transform="rotate(-45 12 12)">
        <rect x="3" y="7" width="18" height="10" rx="5" fill="none" stroke="black" stroke-width="2.1"/>
        <path d="M12 7h4a5 5 0 0 1 0 10h-4V7z" fill="black"/>
      </g>
    """,
    "GeometryTutor32": """
      <polygon points="4,20 20,20 4,4" fill="none" stroke="black" stroke-width="2" stroke-linejoin="round"/>
      <polygon points="8,16 13,16 8,11" fill="none" stroke="black" stroke-width="1.6" stroke-linejoin="round"/>
      <line x1="7" y1="20" x2="7" y2="17.8" stroke="black" stroke-width="1.6"/>
      <line x1="11" y1="20" x2="11" y2="17.8" stroke="black" stroke-width="1.6"/>
      <line x1="15" y1="20" x2="15" y2="17.8" stroke="black" stroke-width="1.6"/>
    """,
    "SdDebugger32": """
      <polygon points="6,3 15,3 19,7 19,21 6,21" fill="none" stroke="black" stroke-width="2" stroke-linejoin="round"/>
      <line x1="9" y1="6" x2="9" y2="9" stroke="black" stroke-width="1.7" stroke-linecap="round"/>
      <line x1="12" y1="6" x2="12" y2="9" stroke="black" stroke-width="1.7" stroke-linecap="round"/>
      <line x1="15" y1="6" x2="15" y2="9" stroke="black" stroke-width="1.7" stroke-linecap="round"/>
      <polyline points="8,15.5 10.5,15.5 11.8,12.5 13.5,18 15,15.5 17,15.5" fill="none" stroke="black" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
    """,
    "EdcTools32": """
      <rect x="2.5" y="7.5" width="19" height="9" rx="2" fill="none" stroke="black" stroke-width="2"/>
      <line x1="8" y1="7.5" x2="8" y2="16.5" stroke="black" stroke-width="1.8"/>
      <line x1="16" y1="7.5" x2="16" y2="16.5" stroke="black" stroke-width="1.8"/>
      <circle cx="12" cy="12" r="2.1" fill="black"/>
    """,
    "StickyLab32": """
      <line x1="9" y1="3" x2="15" y2="3" stroke="black" stroke-width="2" stroke-linecap="round"/>
      <path d="M10 3v5.5L4.5 18a2 2 0 0 0 1.7 3h11.6a2 2 0 0 0 1.7-3L14 8.5V3" fill="none" stroke="black" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
      <polygon points="6.5,16.5 17.5,16.5 19,19.5 5,19.5" fill="black"/>
      <circle cx="11" cy="13.5" r="1.2" fill="black"/>
      <circle cx="13.8" cy="11.5" r="1" fill="black"/>
    """,
    "Weather32": """
      <circle cx="9" cy="8.5" r="3.2" fill="none" stroke="black" stroke-width="2"/>
      <line x1="9" y1="2.5" x2="9" y2="4" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
      <line x1="3" y1="8.5" x2="4.5" y2="8.5" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
      <line x1="4.8" y1="4.3" x2="5.8" y2="5.3" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
      <line x1="13.2" y1="4.3" x2="12.2" y2="5.3" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
      <path d="M8.5 19.5h8.5a3.5 3.5 0 0 0 .5-6.95 4.8 4.8 0 0 0-9.1-1.3A3.5 3.5 0 0 0 8.5 19.5z" fill="white" stroke="black" stroke-width="2" stroke-linejoin="round"/>
    """,
    "BusEta32": """
      <rect x="4" y="3.5" width="16" height="14.5" rx="2.5" fill="none" stroke="black" stroke-width="2"/>
      <rect x="6" y="7" width="12" height="5.5" rx="0.8" fill="none" stroke="black" stroke-width="1.8"/>
      <circle cx="7.5" cy="15.2" r="1.2" fill="black"/>
      <circle cx="16.5" cy="15.2" r="1.2" fill="black"/>
      <rect x="5.5" y="18" width="3" height="2.8" rx="0.8" fill="black"/>
      <rect x="15.5" y="18" width="3" height="2.8" rx="0.8" fill="black"/>
    """,
    "MicroNotes32": """
      <rect x="2.5" y="6" width="19" height="12.5" rx="2" fill="none" stroke="black" stroke-width="2"/>
      <line x1="5.5" y1="10" x2="7.5" y2="10" stroke="black" stroke-width="2" stroke-linecap="round"/>
      <line x1="10.5" y1="10" x2="12.5" y2="10" stroke="black" stroke-width="2" stroke-linecap="round"/>
      <line x1="15.5" y1="10" x2="18.5" y2="10" stroke="black" stroke-width="2" stroke-linecap="round"/>
      <line x1="5.5" y1="14.5" x2="18.5" y2="14.5" stroke="black" stroke-width="2.2" stroke-linecap="round"/>
    """,
    "StreamDeck32": """
      <line x1="12" y1="2" x2="12" y2="5" stroke="black" stroke-width="2" stroke-linecap="round"/>
      <rect x="2.5" y="5" width="19" height="17" rx="2" fill="none" stroke="black" stroke-width="2"/>
      <rect x="5.2" y="7.8" width="2.6" height="2.6" fill="black"/>
      <rect x="10.7" y="7.8" width="2.6" height="2.6" fill="black"/>
      <rect x="16.2" y="7.8" width="2.6" height="2.6" fill="black"/>
      <rect x="5.2" y="12.3" width="2.6" height="2.6" fill="black"/>
      <rect x="10.7" y="12.3" width="2.6" height="2.6" fill="none" stroke="black" stroke-width="1.3"/>
      <rect x="16.2" y="12.3" width="2.6" height="2.6" fill="black"/>
      <rect x="5.2" y="16.8" width="2.6" height="2.6" fill="black"/>
      <rect x="10.7" y="16.8" width="2.6" height="2.6" fill="black"/>
      <rect x="16.2" y="16.8" width="2.6" height="2.6" fill="black"/>
    """,

    # --- PocketPlay 23 Games ---
    "TicTacToe32": """
      <line x1="9" y1="3" x2="9" y2="21" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
      <line x1="15" y1="3" x2="15" y2="21" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
      <line x1="3" y1="9" x2="21" y2="9" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
      <line x1="3" y1="15" x2="21" y2="15" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
      <line x1="3.8" y1="3.8" x2="7" y2="7" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
      <line x1="7" y1="3.8" x2="3.8" y2="7" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
      <circle cx="12" cy="12" r="1.7" fill="none" stroke="black" stroke-width="1.8"/>
      <line x1="17" y1="17" x2="20.2" y2="20.2" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
      <line x1="20.2" y1="17" x2="17" y2="20.2" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
    """,
    "Dungeon32": """
      <path d="M5 21V11a7 7 0 0 1 14 0v10" fill="none" stroke="black" stroke-width="2.2" stroke-linejoin="round"/>
      <line x1="3" y1="21" x2="21" y2="21" stroke="black" stroke-width="2.2" stroke-linecap="round"/>
      <line x1="12" y1="8.5" x2="12" y2="18.5" stroke="black" stroke-width="2" stroke-linecap="round"/>
      <line x1="9" y1="14.5" x2="15" y2="14.5" stroke="black" stroke-width="2" stroke-linecap="round"/>
    """,
    "OneClue32": """
      <rect x="3" y="3" width="12" height="12" rx="1.5" fill="none" stroke="black" stroke-width="2"/>
      <line x1="9" y1="3" x2="9" y2="15" stroke="black" stroke-width="1.5"/>
      <line x1="3" y1="9" x2="15" y2="9" stroke="black" stroke-width="1.5"/>
      <circle cx="15" cy="15" r="4.5" fill="white" stroke="black" stroke-width="2"/>
      <line x1="18.2" y1="18.2" x2="21.5" y2="21.5" stroke="black" stroke-width="2.4" stroke-linecap="round"/>
    """,
    "LightsOut32": """
      <rect x="2.5" y="2.5" width="5" height="5" rx="1" fill="black"/>
      <rect x="9.5" y="2.5" width="5" height="5" rx="1" fill="none" stroke="black" stroke-width="1.8"/>
      <rect x="16.5" y="2.5" width="5" height="5" rx="1" fill="black"/>
      <rect x="2.5" y="9.5" width="5" height="5" rx="1" fill="none" stroke="black" stroke-width="1.8"/>
      <rect x="9.5" y="9.5" width="5" height="5" rx="1" fill="black"/>
      <rect x="16.5" y="9.5" width="5" height="5" rx="1" fill="none" stroke="black" stroke-width="1.8"/>
      <rect x="2.5" y="16.5" width="5" height="5" rx="1" fill="none" stroke="black" stroke-width="1.8"/>
      <rect x="9.5" y="16.5" width="5" height="5" rx="1" fill="black"/>
      <rect x="16.5" y="16.5" width="5" height="5" rx="1" fill="none" stroke="black" stroke-width="1.8"/>
    """,
    "Suguru32": """
      <rect x="3" y="3" width="18" height="18" rx="1.5" fill="none" stroke="black" stroke-width="2"/>
      <polyline points="11,3 11,11 16,11 16,16 21,16" fill="none" stroke="black" stroke-width="2"/>
      <polyline points="3,14 9,14 9,21" fill="none" stroke="black" stroke-width="2"/>
      <circle cx="7" cy="8" r="1.4" fill="black"/>
      <circle cx="16.5" cy="7.5" r="1.4" fill="black"/>
      <circle cx="13" cy="16.5" r="1.4" fill="black"/>
    """,
    "Sokoban32": """
      <rect x="10.5" y="4" width="10.5" height="10.5" rx="1.2" fill="none" stroke="black" stroke-width="2"/>
      <line x1="11" y1="4.5" x2="20.5" y2="14" stroke="black" stroke-width="1.7"/>
      <line x1="20.5" y1="4.5" x2="11" y2="14" stroke="black" stroke-width="1.7"/>
      <line x1="2.5" y1="12" x2="8" y2="12" stroke="black" stroke-width="2.2" stroke-linecap="round"/>
      <polyline points="5.5,9.2 8.5,12 5.5,14.8" fill="none" stroke="black" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
      <line x1="12.5" y1="17.5" x2="16" y2="21" stroke="black" stroke-width="2" stroke-linecap="round"/>
      <line x1="16" y1="17.5" x2="12.5" y2="21" stroke="black" stroke-width="2" stroke-linecap="round"/>
    """,
    "Queens32": """
      <circle cx="12" cy="4.2" r="1.5" fill="black"/>
      <polygon points="4,17 2.5,8.5 7.5,12 12,6.5 16.5,12 21.5,8.5 20,17" fill="none" stroke="black" stroke-width="2" stroke-linejoin="round"/>
      <rect x="4.5" y="18.5" width="15" height="2.4" rx="0.8" fill="black"/>
    """,
    "SymbolDice32": """
      <rect x="3.5" y="3.5" width="17" height="17" rx="3" fill="none" stroke="black" stroke-width="2"/>
      <polygon points="12,6.2 13.8,10.2 18.2,10.8 15,13.8 15.8,18.2 12,16.1 8.2,18.2 9,13.8 5.8,10.8 10.2,10.2" fill="black"/>
    """,
    "PegSolitaire32": """
      <polygon points="9,3 15,3 15,9 21,9 21,15 15,15 15,21 9,21 9,15 3,15 3,9 9,9" fill="none" stroke="black" stroke-width="2" stroke-linejoin="round"/>
      <circle cx="12" cy="6" r="1.3" fill="black"/>
      <circle cx="12" cy="18" r="1.3" fill="black"/>
      <circle cx="6" cy="12" r="1.3" fill="black"/>
      <circle cx="18" cy="12" r="1.3" fill="black"/>
      <circle cx="12" cy="12" r="1.4" fill="none" stroke="black" stroke-width="1.5"/>
    """,
    "TextAdv32": """
      <rect x="2.5" y="4" width="19" height="16" rx="2.2" fill="none" stroke="black" stroke-width="2"/>
      <polyline points="6.5,9 10.2,12 6.5,15" fill="none" stroke="black" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>
      <line x1="12" y1="15.5" x2="17.5" y2="15.5" stroke="black" stroke-width="2.2" stroke-linecap="round"/>
    """,
    "WordLadder32": """
      <line x1="7" y1="2.5" x2="7" y2="21.5" stroke="black" stroke-width="2.2" stroke-linecap="round"/>
      <line x1="17" y1="2.5" x2="17" y2="21.5" stroke="black" stroke-width="2.2" stroke-linecap="round"/>
      <line x1="7" y1="6.5" x2="17" y2="6.5" stroke="black" stroke-width="2"/>
      <line x1="7" y1="12" x2="17" y2="12" stroke="black" stroke-width="2"/>
      <line x1="7" y1="17.5" x2="17" y2="17.5" stroke="black" stroke-width="2"/>
    """,
    "DiceRoller32": """
      <polygon points="12,2.2 21,7.5 21,16.5 12,21.8 3,16.5 3,7.5" fill="none" stroke="black" stroke-width="2" stroke-linejoin="round"/>
      <polygon points="12,6 17.5,15.5 6.5,15.5" fill="none" stroke="black" stroke-width="1.6" stroke-linejoin="round"/>
      <line x1="12" y1="2.2" x2="12" y2="6" stroke="black" stroke-width="1.5"/>
      <line x1="3" y1="7.5" x2="12" y2="6" stroke="black" stroke-width="1.5"/>
      <line x1="21" y1="7.5" x2="12" y2="6" stroke="black" stroke-width="1.5"/>
      <line x1="3" y1="16.5" x2="6.5" y2="15.5" stroke="black" stroke-width="1.5"/>
      <line x1="21" y1="16.5" x2="17.5" y2="15.5" stroke="black" stroke-width="1.5"/>
      <line x1="12" y1="21.8" x2="6.5" y2="15.5" stroke="black" stroke-width="1.5"/>
      <line x1="12" y1="21.8" x2="17.5" y2="15.5" stroke="black" stroke-width="1.5"/>
    """,
    "Nonogram32": """
      <line x1="3.5" y1="5.5" x2="6" y2="5.5" stroke="black" stroke-width="2" stroke-linecap="round"/>
      <line x1="10" y1="3.5" x2="10" y2="6" stroke="black" stroke-width="2" stroke-linecap="round"/>
      <line x1="16.5" y1="3.5" x2="16.5" y2="6" stroke="black" stroke-width="2" stroke-linecap="round"/>
      <rect x="7" y="7.5" width="14" height="14" fill="none" stroke="black" stroke-width="2"/>
      <rect x="8.5" y="9" width="5.5" height="5.5" fill="black"/>
      <rect x="14" y="14.5" width="5.5" height="5.5" fill="black"/>
      <line x1="2.5" y1="11.5" x2="5" y2="11.5" stroke="black" stroke-width="2" stroke-linecap="round"/>
      <line x1="2.5" y1="17.5" x2="5" y2="17.5" stroke="black" stroke-width="2" stroke-linecap="round"/>
    """,
    "Kakuro32": """
      <rect x="3" y="3" width="18" height="18" rx="1.5" fill="none" stroke="black" stroke-width="2"/>
      <line x1="12" y1="3" x2="12" y2="21" stroke="black" stroke-width="1.8"/>
      <line x1="3" y1="12" x2="21" y2="12" stroke="black" stroke-width="1.8"/>
      <polygon points="3,3 12,3 12,12" fill="black"/>
      <line x1="12" y1="3" x2="21" y2="12" stroke="black" stroke-width="1.8"/>
      <line x1="3" y1="12" x2="12" y2="21" stroke="black" stroke-width="1.8"/>
      <circle cx="16.5" cy="16.5" r="1.8" fill="black"/>
    """,
    "BingoCaller32": """
      <circle cx="12" cy="12" r="9" fill="none" stroke="black" stroke-width="2"/>
      <circle cx="12" cy="12" r="4.8" fill="none" stroke="black" stroke-width="1.8"/>
      <circle cx="12" cy="12" r="1.5" fill="black"/>
      <line x1="12" y1="3" x2="12" y2="7.2" stroke="black" stroke-width="1.8"/>
      <line x1="12" y1="16.8" x2="12" y2="21" stroke="black" stroke-width="1.8"/>
    """,
    "IslandMaps32": """
      <path d="M3 16c3-3.5 15-3.5 18 0z" fill="black"/>
      <path d="M12 14c0-3.5 1-6.5 2.5-9" fill="none" stroke="black" stroke-width="2" stroke-linecap="round"/>
      <path d="M14.5 5C12 4.5 9.5 6 8.5 8" fill="none" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
      <path d="M14.5 5c2.5-.5 5 1 6 3" fill="none" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
      <path d="M14.5 5c-1-2.5 1-3 2.5-2" fill="none" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
      <path d="M3 20c2.2 1.2 4 1.2 6 0s4-1.2 6 0 3.8 1.2 6 0" fill="none" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
    """,
    "ThinkAlike32": """
      <path d="M3 6.5A2.5 2.5 0 0 1 5.5 4h7A2.5 2.5 0 0 1 15 6.5v4A2.5 2.5 0 0 1 12.5 13H8l-3.5 2.5V13A2.5 2.5 0 0 1 3 10.5v-4z" fill="none" stroke="black" stroke-width="2" stroke-linejoin="round"/>
      <path d="M9.5 14v1.5A2.5 2.5 0 0 0 12 18h4l3.5 2.5V18a2.5 2.5 0 0 0 2-2.4v-4A2.5 2.5 0 0 0 19 9h-2" fill="none" stroke="black" stroke-width="2" stroke-linejoin="round"/>
    """,
    "AuthorityTracker32": """
      <path d="M12 2.5L4.5 5.5v6c0 5 3.4 9 7.5 10.5 4.1-1.5 7.5-5.5 7.5-10.5v-6L12 2.5z" fill="none" stroke="black" stroke-width="2" stroke-linejoin="round"/>
      <line x1="12" y1="6.5" x2="12" y2="17" stroke="black" stroke-width="2" stroke-linecap="round"/>
      <line x1="7.8" y1="11.5" x2="16.2" y2="11.5" stroke="black" stroke-width="2" stroke-linecap="round"/>
    """,
    "GridGambit32": """
      <rect x="2.5" y="2.5" width="19" height="19" rx="1.8" fill="none" stroke="black" stroke-width="2"/>
      <rect x="4.5" y="4.5" width="3.5" height="3.5" fill="black"/>
      <rect x="12" y="4.5" width="3.5" height="3.5" fill="black"/>
      <rect x="8.2" y="8.2" width="3.5" height="3.5" fill="black"/>
      <rect x="16" y="8.2" width="3.5" height="3.5" fill="black"/>
      <polyline points="6.5,18.5 6.5,13 15.5,13" fill="none" stroke="black" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
      <polygon points="18.5,13 14.5,10.5 14.5,15.5" fill="black"/>
    """,
    "ChessPuzzles32": """
      <path d="M6 20h12v-2.5H6V20zm2-2.5c0-3 1.5-5 3-6.5-.5-1.5 0-3 1.5-4.5L11 4.5 13.5 3l2 2c2 1 3 3 3 5.5 0 3.5-2.5 5.5-5 7H8z" fill="black"/>
      <circle cx="6.5" cy="7.5" r="3" fill="none" stroke="black" stroke-width="1.8"/>
      <line x1="6.5" y1="3.5" x2="6.5" y2="11.5" stroke="black" stroke-width="1.4"/>
      <line x1="2.5" y1="7.5" x2="10.5" y2="7.5" stroke="black" stroke-width="1.4"/>
    """,
    "Polyomino32": """
      <rect x="3" y="3" width="4.2" height="4.2" fill="black"/>
      <rect x="8" y="3" width="4.2" height="4.2" fill="black"/>
      <rect x="8" y="8" width="4.2" height="4.2" fill="black"/>
      <rect x="13" y="8" width="4.2" height="4.2" fill="black"/>
      <rect x="16.5" y="13.5" width="4.2" height="4.2" fill="none" stroke="black" stroke-width="1.8"/>
      <rect x="11.5" y="16.5" width="4.2" height="4.2" fill="none" stroke="black" stroke-width="1.8"/>
      <rect x="6.5" y="16.5" width="4.2" height="4.2" fill="none" stroke="black" stroke-width="1.8"/>
    """,
    "CrownCrest32": """
      <polygon points="4.5,9.5 6,3.5 9.5,7 12,3 14.5,7 18,3.5 19.5,9.5" fill="none" stroke="black" stroke-width="2" stroke-linejoin="round"/>
      <path d="M5 12h14v3.8c0 3.2-3.2 5.4-7 6.5-3.8-1.1-7-3.3-7-6.5V12z" fill="none" stroke="black" stroke-width="2" stroke-linejoin="round"/>
      <line x1="8.5" y1="16" x2="15.5" y2="16" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
    """,
    "LastPiece32": """
      <circle cx="12" cy="7.5" r="2.5" fill="black"/>
      <polygon points="9.5,11.2 14.5,11.2 15.5,16 8.5,16" fill="black"/>
      <rect x="7" y="17" width="10" height="2.4" rx="1" fill="black"/>
      <polyline points="3,7 3,3 7,3" fill="none" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
      <polyline points="17,3 21,3 21,7" fill="none" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
      <polyline points="3,17 3,21 7,21" fill="none" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
      <polyline points="17,21 21,21 21,17" fill="none" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
    """,

    # --- Resource packs (3) ---
    "ResPet32": """
      <rect x="3" y="8" width="18" height="13" rx="2" fill="none" stroke="black" stroke-width="2"/>
      <line x1="3" y1="12" x2="21" y2="12" stroke="black" stroke-width="1.8"/>
      <circle cx="9.2" cy="15.5" r="1.1" fill="black"/>
      <circle cx="14.8" cy="15.5" r="1.1" fill="black"/>
      <circle cx="12" cy="18" r="1.6" fill="black"/>
      <polyline points="8.5,5.5 12,2.5 15.5,5.5" fill="none" stroke="black" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
    """,
    "ResQuest32": """
      <rect x="3" y="8" width="18" height="13" rx="2" fill="none" stroke="black" stroke-width="2"/>
      <line x1="3" y1="12" x2="21" y2="12" stroke="black" stroke-width="1.8"/>
      <polygon points="12,13.8 17,16.5 12,19.2 7,16.5" fill="black"/>
      <polyline points="8.5,5.5 12,2.5 15.5,5.5" fill="none" stroke="black" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
    """,
    "ResIntercept32": """
      <rect x="3" y="8" width="18" height="13" rx="2" fill="none" stroke="black" stroke-width="2"/>
      <line x1="3" y1="12" x2="21" y2="12" stroke="black" stroke-width="1.8"/>
      <path d="M8.5 18a4.5 4.5 0 0 1 7 0" fill="none" stroke="black" stroke-width="1.8" stroke-linecap="round"/>
      <circle cx="12" cy="17.8" r="1.4" fill="black"/>
      <polyline points="8.5,5.5 12,2.5 15.5,5.5" fill="none" stroke="black" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
    """,
}

SCALE = 10  # Render 24x24 onto 240x240 then downsample to 32x32


def color_val(name: str | None) -> int | None:
    if not name or name == "none":
        return None
    if name == "white":
        return 255
    if name == "black":
        return 0
    return 0


def parse_transform(attr: str | None):
    if not attr:
        return lambda x, y: (x, y)
    m = re.match(r"rotate\(\s*([+-]?\d*\.?\d+)(?:\s+([+-]?\d*\.?\d+)\s+([+-]?\d*\.?\d+))?\s*\)", attr.strip())
    if not m:
        return lambda x, y: (x, y)
    deg = float(m.group(1))
    cx = float(m.group(2) or 0)
    cy = float(m.group(3) or 0)
    rad = math.radians(deg)
    ca, sa = math.cos(rad), math.sin(rad)

    def xform(x: float, y: float) -> tuple[float, float]:
        dx, dy = x - cx, y - cy
        return cx + dx * ca - dy * sa, cy + dx * sa + dy * ca

    return xform


def sample_cubic(p0, p1, p2, p3, steps=20):
    pts = []
    for i in range(1, steps + 1):
        t = i / steps
        mt = 1 - t
        x = mt**3 * p0[0] + 3 * mt**2 * t * p1[0] + 3 * mt * t**2 * p2[0] + t**3 * p3[0]
        y = mt**3 * p0[1] + 3 * mt**2 * t * p1[1] + 3 * mt * t**2 * p2[1] + t**3 * p3[1]
        pts.append((x, y))
    return pts


def sample_arc(p0, rx, ry, x_rot_deg, large_arc, sweep, p1, steps=24):
    # Standard SVG endpoint-to-center arc parameterization
    x1, y1 = p0
    x2, y2 = p1
    if rx == 0 or ry == 0 or (abs(x1 - x2) < 1e-6 and abs(y1 - y2) < 1e-6):
        return [p1]
    rx, ry = abs(rx), abs(ry)
    phi = math.radians(x_rot_deg)
    cphi, sphi = math.cos(phi), math.sin(phi)
    dx2 = (x1 - x2) / 2.0
    dy2 = (y1 - y2) / 2.0
    x1p = cphi * dx2 + sphi * dy2
    y1p = -sphi * dx2 + cphi * dy2
    lam = (x1p / rx) ** 2 + (y1p / ry) ** 2
    if lam > 1.0:
        s = math.sqrt(lam)
        rx *= s
        ry *= s
    num = max(0.0, rx * rx * ry * ry - rx * rx * y1p * y1p - ry * ry * x1p * x1p)
    den = rx * rx * y1p * y1p + ry * ry * x1p * x1p
    coef = math.sqrt(num / den) if den > 1e-9 else 0.0
    if large_arc == sweep:
        coef = -coef
    cxp = coef * (rx * y1p) / ry
    cyp = coef * -(ry * x1p) / rx
    cx = cphi * cxp - sphi * cyp + (x1 + x2) / 2.0
    cy = sphi * cxp + cphi * cyp + (y1 + y2) / 2.0

    def vec_angle(ux, uy, vx, vy):
        dot = ux * vx + uy * vy
        mag = math.hypot(ux, uy) * math.hypot(vx, vy)
        ang = math.acos(max(-1.0, min(1.0, dot / mag))) if mag else 0.0
        return -ang if (ux * vy - uy * vx) < 0 else ang

    t1 = vec_angle(1, 0, (x1p - cxp) / rx, (y1p - cyp) / ry)
    dt = vec_angle((x1p - cxp) / rx, (y1p - cyp) / ry, (-x1p - cxp) / rx, (-y1p - cyp) / ry)
    if not sweep and dt > 0:
        dt -= 2 * math.pi
    elif sweep and dt < 0:
        dt += 2 * math.pi

    pts = []
    for i in range(1, steps + 1):
        th = t1 + dt * (i / steps)
        xp = rx * math.cos(th)
        yp = ry * math.sin(th)
        pts.append((cphi * xp - sphi * yp + cx, sphi * xp + cphi * yp + cy))
    return pts


TOKEN_RE = re.compile(r"[A-Za-z]|[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?")


def parse_svg_path(d: str) -> list[tuple[list[tuple[float, float]], bool]]:
    tokens = TOKEN_RE.findall(d)
    subpaths: list[tuple[list[tuple[float, float]], bool]] = []
    cur_pts: list[tuple[float, float]] = []
    cx = cy = sx = sy = 0.0
    cmd = ""
    i = 0

    def is_num(idx: int) -> bool:
        return idx < len(tokens) and not tokens[idx].isalpha()

    def f() -> float:
        nonlocal i
        v = float(tokens[i])
        i += 1
        return v

    while i < len(tokens):
        if tokens[i].isalpha():
            cmd = tokens[i]
            i += 1
            if cmd in ("Z", "z"):
                if cur_pts:
                    subpaths.append((cur_pts, True))
                    cur_pts = []
                cx, cy = sx, sy
                continue
        if cmd in ("M", "m"):
            nx, ny = f(), f()
            if cmd == "m":
                nx += cx
                ny += cy
            if cur_pts:
                subpaths.append((cur_pts, False))
            cx, cy = nx, ny
            sx, sy = cx, cy
            cur_pts = [(cx, cy)]
            cmd = "L" if cmd == "M" else "l"
        elif cmd in ("L", "l"):
            while is_num(i):
                nx, ny = f(), f()
                if cmd == "l":
                    nx += cx
                    ny += cy
                cx, cy = nx, ny
                cur_pts.append((cx, cy))
        elif cmd in ("H", "h"):
            while is_num(i):
                nx = f()
                if cmd == "h":
                    nx += cx
                cx = nx
                cur_pts.append((cx, cy))
        elif cmd in ("V", "v"):
            while is_num(i):
                ny = f()
                if cmd == "v":
                    ny += cy
                cy = ny
                cur_pts.append((cx, cy))
        elif cmd in ("C", "c"):
            while is_num(i):
                x1, y1, x2, y2, nx, ny = f(), f(), f(), f(), f(), f()
                if cmd == "c":
                    x1 += cx; y1 += cy; x2 += cx; y2 += cy; nx += cx; ny += cy
                cur_pts.extend(sample_cubic((cx, cy), (x1, y1), (x2, y2), (nx, ny)))
                cx, cy = nx, ny
        elif cmd in ("S", "s"):
            while is_num(i):
                x2, y2, nx, ny = f(), f(), f(), f()
                if cmd == "s":
                    x2 += cx; y2 += cy; nx += cx; ny += cy
                x1, y1 = cx, cy
                cur_pts.extend(sample_cubic((cx, cy), (x1, y1), (x2, y2), (nx, ny)))
                cx, cy = nx, ny
        elif cmd in ("A", "a"):
            while is_num(i):
                rx, ry, rot, la, sw, nx, ny = f(), f(), f(), int(f()), int(f()), f(), f()
                if cmd == "a":
                    nx += cx; ny += cy
                cur_pts.extend(sample_arc((cx, cy), rx, ry, rot, la, sw, (nx, ny)))
                cx, cy = nx, ny
        else:
            raise ValueError(f"Unsupported SVG path cmd {cmd!r} in {d!r}")

    if cur_pts:
        subpaths.append((cur_pts, False))
    return subpaths


def stroke_polyline(draw: ImageDraw.ImageDraw, pts: list[tuple[float, float]], width: float, fill: int, closed: bool):
    if len(pts) < 2:
        return
    r = max(1.0, width * 0.5)
    seq = pts + [pts[0]] if closed else pts
    for a, b in zip(seq, seq[1:]):
        draw.line([a, b], fill=fill, width=round(width))
    for p in seq:
        draw.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=fill)


def draw_elem(draw: ImageDraw.ImageDraw, elem: ET.Element, xform):
    if elem.tag == "g":
        gx = parse_transform(elem.attrib.get("transform"))
        combined = lambda x, y: xform(*gx(x, y))
        for child in elem:
            draw_elem(draw, child, combined)
        return

    fill = color_val(elem.attrib.get("fill", "black"))
    stroke = color_val(elem.attrib.get("stroke"))
    sw = float(elem.attrib.get("stroke-width", "1")) * SCALE

    def tx(pts):
        return [(p[0] * SCALE, p[1] * SCALE) for p in (xform(x, y) for x, y in pts)]

    if elem.tag == "line":
        pts = tx([(float(elem.attrib["x1"]), float(elem.attrib["y1"])),
                  (float(elem.attrib["x2"]), float(elem.attrib["y2"]))])
        if stroke is not None:
            stroke_polyline(draw, pts, sw, stroke, False)
    elif elem.tag == "polyline":
        nums = [float(v) for v in re.split(r"[\s,]+", elem.attrib["points"].strip()) if v]
        pts = tx(list(zip(nums[0::2], nums[1::2])))
        if fill is not None:
            draw.polygon(pts, fill=fill)
        if stroke is not None:
            stroke_polyline(draw, pts, sw, stroke, False)
    elif elem.tag == "polygon":
        nums = [float(v) for v in re.split(r"[\s,]+", elem.attrib["points"].strip()) if v]
        pts = tx(list(zip(nums[0::2], nums[1::2])))
        if fill is not None:
            draw.polygon(pts, fill=fill)
        if stroke is not None:
            stroke_polyline(draw, pts, sw, stroke, True)
    elif elem.tag == "circle":
        cx, cy = float(elem.attrib["cx"]), float(elem.attrib["cy"])
        r = float(elem.attrib["r"])
        pts = tx([(cx + r * math.cos(2 * math.pi * k / 48), cy + r * math.sin(2 * math.pi * k / 48)) for k in range(48)])
        if fill is not None:
            draw.polygon(pts, fill=fill)
        if stroke is not None:
            stroke_polyline(draw, pts, sw, stroke, True)
    elif elem.tag == "rect":
        x = float(elem.attrib["x"]); y = float(elem.attrib["y"])
        w = float(elem.attrib["width"]); h = float(elem.attrib["height"])
        rx = min(float(elem.attrib.get("rx", 0)), w / 2, h / 2)
        ex = parse_transform(elem.attrib.get("transform"))
        cxform = lambda px, py: xform(*ex(px, py))
        if rx > 0:
            # Build rounded rectangle polygon
            arc_pts = []
            for corner_cx, corner_cy, start_deg in [
                (x + w - rx, y + rx, -90),
                (x + w - rx, y + h - rx, 0),
                (x + rx, y + h - rx, 90),
                (x + rx, y + rx, 180),
            ]:
                for k in range(9):
                    ang = math.radians(start_deg + k * 10)
                    arc_pts.append((corner_cx + rx * math.cos(ang), corner_cy + rx * math.sin(ang)))
            poly = arc_pts
        else:
            poly = [(x, y), (x + w, y), (x + w, y + h), (x, y + h)]
        pts = [(p[0] * SCALE, p[1] * SCALE) for p in (cxform(px, py) for px, py in poly)]
        if fill is not None:
            draw.polygon(pts, fill=fill)
        if stroke is not None:
            stroke_polyline(draw, pts, sw, stroke, True)
    elif elem.tag == "path":
        for subpts, closed in parse_svg_path(elem.attrib["d"]):
            pts = tx(subpts)
            if fill is not None:
                draw.polygon(pts, fill=fill)
            if stroke is not None:
                stroke_polyline(draw, pts, sw, stroke, closed)
    else:
        raise ValueError(f"Unsupported tag: {elem.tag}")


def rasterize_32(body_svg: str) -> Image.Image:
    im = Image.new("L", (24 * SCALE, 24 * SCALE), 255)
    draw = ImageDraw.Draw(im)
    root = ET.fromstring(f"<svg>{body_svg}</svg>")
    for child in root:
        draw_elem(draw, child, lambda x, y: (x, y))
    box = im.point(lambda v: 255 if v < 180 else 0).getbbox()
    if not box:
        raise ValueError("Empty SVG rasterized")
    im = im.crop(box)
    im.thumbnail((28, 28), Image.Resampling.LANCZOS)
    canvas = Image.new("L", (32, 32), 255)
    canvas.paste(im, ((32 - im.width) // 2, (32 - im.height) // 2))
    return canvas.point(lambda v: 255 if v >= 165 else 0)


def pack_bits(im: Image.Image) -> tuple[list[int], int]:
    bits = []
    ys = []
    for y in range(32):
        for x in range(0, 32, 8):
            val = 0
            for b in range(8):
                white = im.getpixel((x + b, y)) != 0
                val |= int(white) << (7 - b)
                if not white:
                    ys.append(y)
            bits.append(val)
    if not ys:
        raise ValueError("No ink pixels after thresholding")
    center = round(sum(ys) / len(ys))
    return bits, center


def main() -> None:
    lines = [
        "#pragma once",
        "#include <Icon.h>",
        "",
        "// Generated by tools_local/gen_app_icons.py.",
        "// Unique 32x32 1-bpp icons for Shelf and App Store entries.",
        "// clang-format off",
        "namespace caticons {",
    ]
    hashes: dict[str, str] = {}
    rendered: list[tuple[str, Image.Image]] = []

    for name, body in SVG_ICONS.items():
        im = rasterize_32(body)
        bits, center = pack_bits(im)
        digest = hashlib.sha256(bytes(bits)).hexdigest()[:16]
        if digest in hashes:
            raise RuntimeError(f"Duplicate bitmap hash between {name} and {hashes[digest]}")
        hashes[digest] = name
        rendered.append((name, im))
        lines.append(f"inline constexpr uint8_t {name}Bits[] = {{")
        for i in range(0, len(bits), 16):
            lines.append("  " + ",".join(f"0x{v:02x}" for v in bits[i : i + 16]) + ",")
        lines.append("};")
        lines.append(f"inline constexpr freeink::Icon {name}{{32, 32, {center}, {name}Bits}};")

    lines.extend(["}  // namespace caticons", "// clang-format on"])
    OUT_HEADER.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {len(rendered)} unique 32x32 icons to {OUT_HEADER}")

    cols = 10
    rows = (len(rendered) + cols - 1) // cols
    cell = 84
    sheet = Image.new("RGB", (cols * cell, rows * cell), (245, 245, 245))
    draw = ImageDraw.Draw(sheet)
    for idx, (name, im) in enumerate(rendered):
        r, c = divmod(idx, cols)
        ox, oy = c * cell + 10, r * cell + 4
        scaled = im.resize((64, 64), Image.Resampling.NEAREST).convert("RGB")
        sheet.paste(scaled, (ox, oy))
        draw.text((c * cell + 4, r * cell + 70), name[:-2][:12], fill=(0, 0, 0))
    preview_path = Path(
        r"C:\Users\ADMIN\.t3\userdata\providers\antigravity\ba53bf13fd66a3673326a5de8a7881e9bc629d0f3563e2ece64dcf7585ed3ee9\antigravity-acp\brain\747743e2-953c-4411-9cf8-3c218640608a\scratch\icons_preview.png"
    )
    preview_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(preview_path)
    print(f"Saved preview sheet: {preview_path}")


if __name__ == "__main__":
    main()
