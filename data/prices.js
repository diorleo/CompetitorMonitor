// prices.js — Product price data for MOZA Competitor Price Monitor
// Auto-updated by GitHub Actions (monthly)
// Last auto update: 2026-12
const DATA_LAST_UPDATE = '2026-12';
const DATA_BUILD = 'v2.2';

const BRAND_COLORS = {
  'MOZA': '#e63946',
  'Fanatec': '#4895ef',
  'Simagic': '#9b72cf',
  'Logitech': '#2dc653',
  'Thrustmaster': '#f4a261',
  'Asetek': '#43d9d1',
  'PXN': '#ffc107',
  'Thermaltake': '#6c757d',
  'Honeycomb': '#20c997',
  'Virpil': '#e83e8c',
  'VKB': '#fd7e14',
  'Winwing': '#0dcaf0',
};

// Racing sim products data — MOZA prices from us.mozaracing.com (Jul 2026)
const RACING_PRODUCTS = [
  // --- MOZA RS series (official USD prices from us.mozaracing.com) ---
  { brand: 'MOZA', cat: 'Bundle', name: 'R3 Racing Bundle for PC', price: 259, note: 'Sale $299→$259, 3.9Nm' },
  { brand: 'MOZA', cat: 'Bundle', name: 'R3 Racing Bundle for XBOX & PC', price: 319, note: 'Sale $399→$319, 3.9Nm' },
  { brand: 'MOZA', cat: 'Bundle', name: 'R5 Racing Simulator Bundle', price: 379, note: 'Sale $599→$379, 5.5Nm' },
  { brand: 'MOZA', cat: 'Bundle', name: 'R5 Trucking Bundle', price: 469, note: 'Sale $549→$469, 5.5Nm' },
  { brand: 'MOZA', cat: 'Wheel Base', name: 'R9 V3 Direct Drive (9Nm)', price: 299, note: 'Sale $349→$299' },
  { brand: 'MOZA', cat: 'Wheel Base', name: 'R12 V2 Direct Drive (12Nm)', price: 399, note: 'Sale $469→$399' },
  { brand: 'MOZA', cat: 'Wheel Base', name: 'R21 Ultra Direct Drive (21Nm)', price: 699, note: '21Nm' },
  { brand: 'MOZA', cat: 'Wheel Base', name: 'R25 Ultra True Torque (25Nm)', price: 899, note: '25Nm' },
  { brand: 'MOZA', cat: 'Steering Wheel', name: 'ESX Steering Wheel', price: 129, note: 'PC & Xbox, Sale $139→$129' },
  { brand: 'MOZA', cat: 'Steering Wheel', name: 'CS V2P Steering Wheel', price: 229, note: 'Sale $279→$229' },
  { brand: 'MOZA', cat: 'Steering Wheel', name: 'CS Pro Steering Wheel', price: 329, note: '325mm' },
  { brand: 'MOZA', cat: 'Steering Wheel', name: 'RS V2 Steering Wheel', price: 339.0, note: 'Sale $439→$369' },
  { brand: 'MOZA', cat: 'Steering Wheel', name: 'KS Steering Wheel', price: 189.0, note: 'Sale $279→$229' },
  { brand: 'MOZA', cat: 'Steering Wheel', name: 'KS Pro Steering Wheel', price: 329, note: '300mm' },
  { brand: 'MOZA', cat: 'Steering Wheel', name: 'GS V2P GT Wheel', price: 339.0, note: 'Sale $399→$369' },
  { brand: 'MOZA', cat: 'Steering Wheel', name: 'FSR2 Formula Wheel', price: 599.0, note: '280mm' },
  { brand: 'MOZA', cat: 'Steering Wheel', name: 'Vision GS Steering Wheel', price: 699, note: 'Sale $749→$699' },
  { brand: 'MOZA', cat: 'Steering Wheel', name: 'TSW Truck Wheel', price: 229, note: 'Sale $299→$229' },
  { brand: 'MOZA', cat: 'Steering Wheel', name: 'Lamborghini Essenza SCV12', price: 1299, note: 'Licensed' },
  { brand: 'MOZA', cat: 'Steering Wheel', name: 'Lamborghini Revuelto', price: 399, note: 'Licensed, 340mm' },
  { brand: 'MOZA', cat: 'Steering Wheel', name: 'Porsche MISSION R SW', price: 1299, note: 'Licensed' },
  { brand: 'MOZA', cat: 'Pedal', name: 'SRP2 Pedals', price: 129.0, note: 'Dual 100kg' },
  { brand: 'MOZA', cat: 'Pedal', name: 'CRP2 Load Cell Pedals', price: 369, note: 'Sale $399→$369' },
  { brand: 'MOZA', cat: 'Pedal', name: 'mBooster Active Pedal', price: 759, note: 'Sale $799→$759' },
  { brand: 'MOZA', cat: 'Pedal', name: 'mBooster Pedal Set', price: 949, note: 'Sale $999→$949' },
  { brand: 'MOZA', cat: 'Accessory', name: 'HGP Shifter', price: 149, note: '' },
  { brand: 'MOZA', cat: 'Accessory', name: 'HBP Handbrake', price: 99, note: '' },

  // --- Fanatec (official store prices) ---
  { brand: 'Fanatec', cat: 'Wheel Base', name: 'CSL DD QR2 (5Nm)', price: 329.99, note: 'Entry DD' },
  { brand: 'Fanatec', cat: 'Wheel Base', name: 'CSL DD+ (8Nm)', price: 599.99, note: 'Boost kit' },
  { brand: 'Fanatec', cat: 'Wheel Base', name: 'GT DD Pro (8Nm)', price: 499.99, note: 'PlayStation' },
  { brand: 'Fanatec', cat: 'Wheel Base', name: 'ClubSport DD (15Nm)', price: 549.99, note: '15Nm holding' },
  { brand: 'Fanatec', cat: 'Wheel Base', name: 'Podium DD (25Nm)', price: 899.99, note: 'New flagship' },
  { brand: 'Fanatec', cat: 'Steering Wheel', name: 'CSL GT3 Wheel', price: 179.99, note: 'QR2 Lite' },
  { brand: 'Fanatec', cat: 'Steering Wheel', name: 'CSL Elite Porsche VGT', price: 349.99, note: '' },
  { brand: 'Fanatec', cat: 'Steering Wheel', name: 'ClubSport Formula V3', price: 299.99, note: '' },
  { brand: 'Fanatec', cat: 'Steering Wheel', name: 'ClubSport RS V2', price: 369.99, note: '' },
  { brand: 'Fanatec', cat: 'Steering Wheel', name: 'Podium Porsche 911 GT3 R', price: 774.99, note: 'Leather' },
  { brand: 'Fanatec', cat: 'Steering Wheel', name: 'Podium BMW M4 GT3', price: 1599.99, note: '' },
  { brand: 'Fanatec', cat: 'Pedal', name: 'CSL Pedals', price: 119.99, note: 'Entry' },
  { brand: 'Fanatec', cat: 'Pedal', name: 'CSL Pedals LC', price: 219.98, note: 'Load cell' },
  { brand: 'Fanatec', cat: 'Pedal', name: 'CSL Elite Pedals V2', price: 269.99, note: '90kg' },
  { brand: 'Fanatec', cat: 'Pedal', name: 'ClubSport Pedals V3', price: 349.99, note: '90kg' },
  { brand: 'Fanatec', cat: 'Pedal', name: 'ClubSport Pedals V3 Inverted', price: 449.99, note: '' },
  { brand: 'Fanatec', cat: 'Accessory', name: 'CSL Shifter', price: 249.99, note: 'SQ V1.5' },
  { brand: 'Fanatec', cat: 'Accessory', name: 'ClubSport Handbrake V2', price: 179.99, note: '' },
  { brand: 'Fanatec', cat: 'Bundle', name: 'CSL DD QR2 Ready2Race', price: 540, note: 'Base+wheel+pedals' },
  { brand: 'Fanatec', cat: 'Bundle', name: 'GT DD Pro Ready2Race', price: 999, note: 'PS bundle' },

  // --- Simagic ---
  { brand: 'Simagic', cat: 'Wheel Base', name: 'Alpha EVO Sport (9Nm)', price: 399, note: '9Nm' },
  { brand: 'Simagic', cat: 'Wheel Base', name: 'Alpha EVO (12Nm)', price: 519.0, note: '12Nm' },
  { brand: 'Simagic', cat: 'Wheel Base', name: 'Alpha EVO Pro (18Nm)', price: 699, note: '18Nm' },
  { brand: 'Simagic', cat: 'Wheel Base', name: 'Alpha EVO Ultra (28Nm)', price: 969.0, note: '28Nm' },
  { brand: 'Simagic', cat: 'Steering Wheel', name: 'GT Neo Steering Wheel', price: 209.0, note: 'Carbon fiber' },
  { brand: 'Simagic', cat: 'Steering Wheel', name: 'FX Pro Steering Wheel', price: 499.0, note: '' },
  { brand: 'Simagic', cat: 'Steering Wheel', name: 'FX EVO Steering Wheel', price: 549, note: '' },
  { brand: 'Simagic', cat: 'Pedal', name: 'P500 Pedals', price: 149.0, note: 'Load cell' },
  { brand: 'Simagic', cat: 'Pedal', name: 'P1000 Pedals', price: 469.0, note: '3-pedal' },
  { brand: 'Simagic', cat: 'Pedal', name: 'P700 Pedals (dual)', price: 189.0, note: '2-pedal' },
  { brand: 'Simagic', cat: 'Accessory', name: 'DS-8X Shifter', price: 269.0, note: '' },
  { brand: 'Simagic', cat: 'Bundle', name: 'EVO Sport + GT Neo Bundle', price: 568.0, note: '9Nm+wheel' },
  { brand: 'Simagic', cat: 'Bundle', name: 'EVO Pro + FX Pro Bundle', price: 1049, note: '18Nm+wheel' },

  // --- Asetek ---
  { brand: 'Asetek', cat: 'Wheel Base', name: 'Initium Direct Drive Base', price: 349, note: '~5Nm est.' },
  { brand: 'Asetek', cat: 'Wheel Base', name: 'Initium Boost Kit (8Nm)', price: 89, note: 'Upgrade' },
  { brand: 'Asetek', cat: 'Steering Wheel', name: 'Initium Steering Wheel', price: 149, note: '' },
  { brand: 'Asetek', cat: 'Pedal', name: 'Initium Pedal Set', price: 119, note: '2-pedal' },
  { brand: 'Asetek', cat: 'Pedal', name: 'Initium Clutch Upgrade', price: 39, note: '' },
  { brand: 'Asetek', cat: 'Bundle', name: 'Initium Racing Bundle (PC)', price: 599, note: 'Base+wheel+pedals' },
  { brand: 'Asetek', cat: 'Bundle', name: 'La Prima Formula + Base', price: 669, note: '' },
  { brand: 'Asetek', cat: 'Bundle', name: 'La Prima GT + Base', price: 711, note: '' },

  // --- Logitech (official store prices) ---
  { brand: 'Logitech', cat: 'Wheel Base', name: 'G923 TRUEFORCE (2.3Nm)', price: 299.99, note: 'Sale $50 off' },
  { brand: 'Logitech', cat: 'Wheel Base', name: 'G29 / G920 (2.3Nm)', price: 199, note: 'PS/PC or Xbox/PC' },
  { brand: 'Logitech', cat: 'Wheel Base', name: 'PRO Racing Wheel (11Nm DD)', price: 999, note: 'Direct Drive' },
  { brand: 'Logitech', cat: 'Pedal', name: 'PRO Racing Pedals', price: 349, note: 'Load cell' },
  { brand: 'Logitech', cat: 'Accessory', name: 'Driving Force Shifter', price: 59.99, note: '' },
  { brand: 'Logitech', cat: 'Bundle', name: 'G923 Racing Wheel + Pedals', price: 299.99, note: '2.3Nm, shifter free' },

  // --- Thrustmaster (official store prices) ---
  { brand: 'Thrustmaster', cat: 'Wheel Base', name: 'T128 (2Nm)', price: 199, note: 'Entry' },
  { brand: 'Thrustmaster', cat: 'Wheel Base', name: 'T248 (3Nm)', price: 349.99, note: 'Hybrid drive' },
  { brand: 'Thrustmaster', cat: 'Wheel Base', name: 'T300 RS GT (3.5Nm)', price: 399.99, note: 'Belt-driven' },
  { brand: 'Thrustmaster', cat: 'Wheel Base', name: 'TX Racing Wheel (3.5Nm)', price: 299.99, note: 'Xbox' },
  { brand: 'Thrustmaster', cat: 'Wheel Base', name: 'T-GT II (3.5Nm)', price: 699.99, note: 'Premium belt' },
  { brand: 'Thrustmaster', cat: 'Pedal', name: 'T-LCM Pedals', price: 229.99, note: 'Load cell' },
  { brand: 'Thrustmaster', cat: 'Pedal', name: 'T3PM Pedals', price: 129.99, note: 'Magnetic' },
  { brand: 'Thrustmaster', cat: 'Bundle', name: 'T248 + T3PM Bundle', price: 349.99, note: 'Xbox/PC' },

  // --- PXN (official store prices) ---
  { brand: 'PXN', cat: 'Wheel Base', name: 'V9 GEN2 Bundle', price: 139.99, note: 'Entry level' },
  { brand: 'PXN', cat: 'Wheel Base', name: 'V10 Ultra Bundle', price: 239.0, note: '3.2Nm' },
  { brand: 'PXN', cat: 'Wheel Base', name: 'VD6 Base (6Nm)', price: 329, note: 'DD, solo' },
  { brand: 'PXN', cat: 'Wheel Base', name: 'VD10 Base (10Nm)', price: 369, note: 'DD, solo' },
  { brand: 'PXN', cat: 'Steering Wheel', name: 'GT ONE Steering Wheel', price: 199.0, note: '' },
  { brand: 'PXN', cat: 'Steering Wheel', name: 'W DS R2 Wheel', price: 159.0, note: '' },
  { brand: 'PXN', cat: 'Steering Wheel', name: 'W CS R2 Wheel', price: 199.0, note: '' },
  { brand: 'PXN', cat: 'Pedal', name: 'Vector X Pedals', price: 129, note: '' },
  { brand: 'PXN', cat: 'Pedal', name: 'PD HM Pedals', price: 79.99, note: '' },
  { brand: 'PXN', cat: 'Accessory', name: 'SF SH Shifter', price: 299, note: '' },
  { brand: 'PXN', cat: 'Accessory', name: 'HB S Handbrake', price: 85.99, note: '' },
  { brand: 'PXN', cat: 'Bundle', name: 'VD6 Bundle', price: 299.0, note: 'Base+wheel+pedals' },
  { brand: 'PXN', cat: 'Bundle', name: 'VD10+W CS R2 Bundle', price: 539, note: '10Nm DD' },

  // --- Thermaltake (official store prices) ---
  { brand: 'Thermaltake', cat: 'Bundle', name: 'G6 DD Wheel + Pedals Bundle', price: 699.99, note: '6Nm DD' },
  { brand: 'Thermaltake', cat: 'Wheel Base', name: 'G6 Direct Drive Base (6Nm)', price: 499.99, note: 'Est. USD' },
  { brand: 'Thermaltake', cat: 'Wheel Base', name: 'GRB G15 DD Base (15Nm)', price: 999.99, note: '15Nm DD' },
  { brand: 'Thermaltake', cat: 'Steering Wheel', name: 'F100 Formula Wheel', price: 229.99, note: '' },
  { brand: 'Thermaltake', cat: 'Pedal', name: 'XRP-L1 Loadcell Pedals', price: 1399.99, note: 'High-end' },
];

// Flight sim products data — MOZA prices from us.mozaracing.com (Jul 2026)
const FLIGHT_PRODUCTS = [
  // --- MOZA AS series (official USD prices) ---
  { brand: 'MOZA', cat: 'Bundle', name: 'AB6 Flight Simulator', price: 369.0, note: '6Nm 2-servo' },
  { brand: 'MOZA', cat: 'Base', name: 'AB9 FFB Base (12Nm)', price: 499, note: 'Sale $549→$499' },
  { brand: 'MOZA', cat: 'Base', name: 'AY210 FFB Yoke Base', price: 699, note: '9Nm' },
  { brand: 'MOZA', cat: 'Bundle', name: 'AY210 FFB Yoke Bundle', price: 848, note: 'Sale $868→$848' },
  { brand: 'MOZA', cat: 'Grip', name: 'MHG Flight Stick', price: 99, note: '29 signals' },
  { brand: 'MOZA', cat: 'Grip', name: 'MH16 Flightstick', price: 149, note: 'Sale $169→$149' },
  { brand: 'MOZA', cat: 'Grip', name: 'MA3X Sidestick', price: 79, note: '12 signals' },
  { brand: 'MOZA', cat: 'Grip', name: 'MFY YOKE Grip', price: 129, note: '34 signals' },
  { brand: 'MOZA', cat: 'Throttle', name: 'MTP Throttle Panel', price: 299, note: 'Sale $329→$299' },
  { brand: 'MOZA', cat: 'Throttle', name: 'MTQ Throttle Quadrant', price: 199, note: 'Modular' },
  { brand: 'MOZA', cat: 'Throttle', name: 'MTLP Take-off Landing Panel', price: 149, note: '27 switches' },
  { brand: 'MOZA', cat: 'Rudder', name: 'MRP Rudder Pedals', price: 319.0, note: 'All-metal' },
  { brand: 'MOZA', cat: 'Accessory', name: 'Z-Axis Module', price: 89, note: '' },
  { brand: 'MOZA', cat: 'Accessory', name: 'Flight Base Table Clamp', price: 49, note: 'Sale $59→$49' },
  { brand: 'MOZA', cat: 'Accessory', name: 'Table Clamp For Yoke', price: 19, note: 'Sale $25→$19' },
  { brand: 'MOZA', cat: 'Accessory', name: 'TQB Throttle Module', price: 35.0, note: '' },
  { brand: 'MOZA', cat: 'Accessory', name: 'TQA Throttle Module', price: 35.0, note: '' },
  { brand: 'MOZA', cat: 'Accessory', name: 'MRP Adjustable Damper', price: 59.0, note: 'Optional' },
  { brand: 'MOZA', cat: 'Accessory', name: 'Flight Base Mount Adapter', price: 25, note: '' },

  // --- Logitech Flight ---
  { brand: 'Logitech', cat: 'Base', name: 'Pro Flight Yoke System', price: 249, note: 'Yoke+throttle' },
  { brand: 'Logitech', cat: 'Throttle', name: 'Pro Flight Throttle Quadrant', price: 99, note: '' },
  { brand: 'Logitech', cat: 'Rudder', name: 'Pro Flight Rudder Pedals', price: 129, note: '' },
  { brand: 'Logitech', cat: 'Grip', name: 'Pro Flight X56 HOTAS', price: 249, note: 'Stick+throttle' },
  { brand: 'Logitech', cat: 'Grip', name: 'Pro Flight X52 HOTAS', price: 169, note: 'Stick+throttle' },

  // --- Thrustmaster Flight ---
  { brand: 'Thrustmaster', cat: 'Grip', name: 'T.Flight HOTAS X', price: 79, note: 'PC/Xbox' },
  { brand: 'Thrustmaster', cat: 'Grip', name: 'T.16000M FCS Flight Pack', price: 199, note: 'Stick+throttle+pedals' },
  { brand: 'Thrustmaster', cat: 'Base', name: 'TCA Yoke Pack (Boeing)', price: 399, note: 'Yoke+throttle' },
  { brand: 'Thrustmaster', cat: 'Throttle', name: 'TCA Captain Pack (Airbus)', price: 299, note: 'Stick+throttle' },
  { brand: 'Thrustmaster', cat: 'Rudder', name: 'TFRP Rudder Pedals', price: 129, note: '' },
  { brand: 'Thrustmaster', cat: 'Grip', name: 'T16000M FCS Flight Stick', price: 69, note: '' },

  // --- Honeycomb (flight focus) (official store prices) ---
  { brand: 'Honeycomb', cat: 'Base', name: 'Alpha Flight Controls Yoke', price: 299.99, note: 'Yoke+switch' },
  { brand: 'Honeycomb', cat: 'Throttle', name: 'Bravo Throttle Quadrant', price: 299.99, note: '' },
  { brand: 'Honeycomb', cat: 'Rudder', name: 'Charlie Rudder Pedals', price: 349.99, note: 'Est. USD' },

  // --- PXN Flight (NAVOS series announced) ---
  { brand: 'PXN', cat: 'Grip', name: 'NAVOS Flight Stick (announced)', price: 149, note: 'Est. USD' },
  { brand: 'PXN', cat: 'Base', name: 'NAVOS Yoke System (announced)', price: 249, note: 'Est. USD' },

  // --- Virpil (EUR converted to USD, official EU store) ---
  { brand: 'Virpil', cat: 'Grip', name: 'Alpha Prime Grip [R]', price: 289.95, note: '€249.95' },
  { brand: 'Virpil', cat: 'Grip', name: 'Alpha Prime Grip [L]', price: 289.95, note: '€249.95' },
  { brand: 'Virpil', cat: 'Base', name: 'WarBRD-D Base', price: 259.95, note: '€219.95' },
  { brand: 'Virpil', cat: 'Base', name: 'MongoosT-50CM3 Base', price: 369.95, note: '€319.95' },
  { brand: 'Virpil', cat: 'Throttle', name: 'VMAX Prime Throttle', price: 499.95, note: '€429.95' },
  { brand: 'Virpil', cat: 'Throttle', name: 'CDT-VMAX Throttle', price: 269.95, note: '€229.95' },

  // --- VKB (mid-high flight) ---
  { brand: 'VKB', cat: 'Grip', name: 'Gunfighter Mk.IV Grip', price: 199, note: '' },
  { brand: 'VKB', cat: 'Base', name: 'Gunfighter Mk.IV Base', price: 249, note: 'Magnetic base' },
  { brand: 'VKB', cat: 'Throttle', name: 'STECS Mini Plus Throttle', price: 179, note: '' },
  { brand: 'VKB', cat: 'Rudder', name: 'TKP-RP Rudders', price: 239, note: '' },

  // --- Winwing (flight) ---
  { brand: 'Winwing', cat: 'Base', name: 'Orion 2 HOTAS Base', price: 199, note: '' },
  { brand: 'Winwing', cat: 'Grip', name: 'F-16EX Grip', price: 129, note: '' },
  { brand: 'Winwing', cat: 'Throttle', name: 'Orion 2 Throttle', price: 249, note: '' },
];
const DATA_CHECK_STATUS = {"checked_at": "2026-12-29T07:43:03+00:00", "brands": {"MOZA": {"matched": 24, "conflicts": 0, "total": 46, "sources_attempted": 1, "sources_succeeded": 1}, "Fanatec": {"matched": 12, "conflicts": 0, "total": 20, "sources_attempted": 5, "sources_succeeded": 5}, "Simagic": {"matched": 11, "conflicts": 0, "total": 13, "sources_attempted": 1, "sources_succeeded": 1}, "Logitech": {"matched": 0, "conflicts": 0, "total": 11, "sources_attempted": 1, "sources_succeeded": 0}, "Thrustmaster": {"matched": 0, "conflicts": 0, "total": 14, "sources_attempted": 0, "sources_succeeded": 0}, "PXN": {"matched": 8, "conflicts": 0, "total": 15, "sources_attempted": 1, "sources_succeeded": 1}, "Thermaltake": {"matched": 2, "conflicts": 0, "total": 5, "sources_attempted": 1, "sources_succeeded": 1}, "Honeycomb": {"matched": 2, "conflicts": 0, "total": 3, "sources_attempted": 1, "sources_succeeded": 1}, "Asetek": {"matched": 0, "conflicts": 0, "total": 8, "sources_attempted": 1, "sources_succeeded": 0}, "VKB": {"matched": 0, "conflicts": 0, "total": 4, "sources_attempted": 1, "sources_succeeded": 1}, "Virpil": {"matched": 6, "conflicts": 0, "total": 6, "sources_attempted": 6, "sources_succeeded": 6}, "Winwing": {"matched": 0, "conflicts": 0, "total": 3, "sources_attempted": 1, "sources_succeeded": 0}}, "products": [{"brand": "Asetek", "category": "Bundle", "name": "Initium Racing Bundle (PC)", "status": "unverified", "verified_price": null}, {"brand": "Asetek", "category": "Bundle", "name": "La Prima Formula + Base", "status": "unverified", "verified_price": null}, {"brand": "Asetek", "category": "Bundle", "name": "La Prima GT + Base", "status": "unverified", "verified_price": null}, {"brand": "Asetek", "category": "Pedal", "name": "Initium Clutch Upgrade", "status": "unverified", "verified_price": null}, {"brand": "Asetek", "category": "Pedal", "name": "Initium Pedal Set", "status": "unverified", "verified_price": null}, {"brand": "Asetek", "category": "Steering Wheel", "name": "Initium Steering Wheel", "status": "unverified", "verified_price": null}, {"brand": "Asetek", "category": "Wheel Base", "name": "Initium Boost Kit (8Nm)", "status": "unverified", "verified_price": null}, {"brand": "Asetek", "category": "Wheel Base", "name": "Initium Direct Drive Base", "status": "unverified", "verified_price": null}, {"brand": "Fanatec", "category": "Accessory", "name": "CSL Shifter", "status": "unverified", "verified_price": null}, {"brand": "Fanatec", "category": "Accessory", "name": "ClubSport Handbrake V2", "status": "verified", "verified_price": 179.99, "sources": ["https://www.fanatec.com/us/en/p/add-ons/crd-9050002-ww/clubsport-handbrake"]}, {"brand": "Fanatec", "category": "Bundle", "name": "CSL DD QR2 Ready2Race", "status": "unverified", "verified_price": null}, {"brand": "Fanatec", "category": "Bundle", "name": "GT DD Pro Ready2Race", "status": "unverified", "verified_price": null}, {"brand": "Fanatec", "category": "Pedal", "name": "CSL Elite Pedals V2", "status": "verified", "verified_price": 269.99, "sources": ["https://www.fanatec.com/us/en/p/pedals/csl_ep_v2/csl-elite-pedals-v2"]}, {"brand": "Fanatec", "category": "Pedal", "name": "CSL Pedals", "status": "verified", "verified_price": 119.99, "sources": ["https://www.fanatec.com/us/en/p/pedals/csl_p/csl-pedals"]}, {"brand": "Fanatec", "category": "Pedal", "name": "CSL Pedals LC", "status": "verified", "verified_price": 219.98, "sources": ["https://www.fanatec.com/us/en/p/pedals/csl_p_lc/csl_pedals_lc"]}, {"brand": "Fanatec", "category": "Pedal", "name": "ClubSport Pedals V3", "status": "verified", "verified_price": 349.99, "sources": ["https://www.fanatec.com/us/en/p/pedals/csp_v3/clubsport-pedals-v3"]}, {"brand": "Fanatec", "category": "Pedal", "name": "ClubSport Pedals V3 Inverted", "status": "verified", "verified_price": 449.99, "sources": ["https://www.fanatec.com/us/en/p/pedals/csp_v3i/clubsport-pedals-v3-inverted"]}, {"brand": "Fanatec", "category": "Steering Wheel", "name": "CSL Elite Porsche VGT", "status": "unverified", "verified_price": null}, {"brand": "Fanatec", "category": "Steering Wheel", "name": "CSL GT3 Wheel", "status": "verified", "verified_price": 179.99, "sources": ["https://www.fanatec.com/us/en/p/steering-wheels/crd-9020021-ww/csl-steering-wheel-gt3"]}, {"brand": "Fanatec", "category": "Steering Wheel", "name": "ClubSport Formula V3", "status": "verified", "verified_price": 299.99, "sources": ["https://www.fanatec.com/us/en/p/steering-wheels/crd-9020019-ww/clubsport-formula-v3"]}, {"brand": "Fanatec", "category": "Steering Wheel", "name": "ClubSport RS V2", "status": "unverified", "verified_price": null}, {"brand": "Fanatec", "category": "Steering Wheel", "name": "Podium BMW M4 GT3", "status": "unverified", "verified_price": null}, {"brand": "Fanatec", "category": "Steering Wheel", "name": "Podium Porsche 911 GT3 R", "status": "unverified", "verified_price": null}, {"brand": "Fanatec", "category": "Wheel Base", "name": "CSL DD QR2 (5Nm)", "status": "verified", "verified_price": 329.99, "sources": ["https://www.fanatec.com/us/en/p/wheel-bases/csl_dd_qr2l_90_us/csl-dd-qr2l-5-nm-us"]}, {"brand": "Fanatec", "category": "Wheel Base", "name": "CSL DD+ (8Nm)", "status": "unverified", "verified_price": null}, {"brand": "Fanatec", "category": "Wheel Base", "name": "ClubSport DD (15Nm)", "status": "verified", "verified_price": 549.99, "sources": ["https://www.fanatec.com/us/en/p/wheel-bases/cs_dd_us/clubsport-dd-us"]}, {"brand": "Fanatec", "category": "Wheel Base", "name": "GT DD Pro (8Nm)", "status": "verified", "verified_price": 499.99, "sources": ["https://www.fanatec.com/us/en/p/wheel-bases/crd-9020006-us/gran-turismo-dd-pro-wheel-base-qr2-us"]}, {"brand": "Fanatec", "category": "Wheel Base", "name": "Podium DD (25Nm)", "status": "verified", "verified_price": 899.99, "sources": ["https://www.fanatec.com/us/en/p/wheel-bases/crd-9020022-us/podium-dd-us"]}, {"brand": "Honeycomb", "category": "Base", "name": "Alpha Flight Controls Yoke", "status": "unverified", "verified_price": null}, {"brand": "Honeycomb", "category": "Rudder", "name": "Charlie Rudder Pedals", "status": "verified", "verified_price": 349.99, "sources": ["https://flyhoneycomb.com/collections/all"]}, {"brand": "Honeycomb", "category": "Throttle", "name": "Bravo Throttle Quadrant", "status": "verified", "verified_price": 299.99, "sources": ["https://flyhoneycomb.com/collections/all"]}, {"brand": "Logitech", "category": "Accessory", "name": "Driving Force Shifter", "status": "unverified", "verified_price": null}, {"brand": "Logitech", "category": "Base", "name": "Pro Flight Yoke System", "status": "unverified", "verified_price": null}, {"brand": "Logitech", "category": "Bundle", "name": "G923 Racing Wheel + Pedals", "status": "unverified", "verified_price": null}, {"brand": "Logitech", "category": "Grip", "name": "Pro Flight X52 HOTAS", "status": "unverified", "verified_price": null}, {"brand": "Logitech", "category": "Grip", "name": "Pro Flight X56 HOTAS", "status": "unverified", "verified_price": null}, {"brand": "Logitech", "category": "Pedal", "name": "PRO Racing Pedals", "status": "unverified", "verified_price": null}, {"brand": "Logitech", "category": "Rudder", "name": "Pro Flight Rudder Pedals", "status": "unverified", "verified_price": null}, {"brand": "Logitech", "category": "Throttle", "name": "Pro Flight Throttle Quadrant", "status": "unverified", "verified_price": null}, {"brand": "Logitech", "category": "Wheel Base", "name": "G29 / G920 (2.3Nm)", "status": "unverified", "verified_price": null}, {"brand": "Logitech", "category": "Wheel Base", "name": "G923 TRUEFORCE (2.3Nm)", "status": "unverified", "verified_price": null}, {"brand": "Logitech", "category": "Wheel Base", "name": "PRO Racing Wheel (11Nm DD)", "status": "unverified", "verified_price": null}, {"brand": "MOZA", "category": "Accessory", "name": "Flight Base Mount Adapter", "status": "verified", "verified_price": 25.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Accessory", "name": "Flight Base Table Clamp", "status": "verified", "verified_price": 49.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Accessory", "name": "HBP Handbrake", "status": "verified", "verified_price": 99.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Accessory", "name": "HGP Shifter", "status": "verified", "verified_price": 149.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Accessory", "name": "MRP Adjustable Damper", "status": "verified", "verified_price": 59.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Accessory", "name": "TQA Throttle Module", "status": "verified", "verified_price": 35.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Accessory", "name": "TQB Throttle Module", "status": "verified", "verified_price": 35.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Accessory", "name": "Table Clamp For Yoke", "status": "verified", "verified_price": 19.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Accessory", "name": "Z-Axis Module", "status": "verified", "verified_price": 89.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Base", "name": "AB9 FFB Base (12Nm)", "status": "unverified", "verified_price": null}, {"brand": "MOZA", "category": "Base", "name": "AY210 FFB Yoke Base", "status": "unverified", "verified_price": null}, {"brand": "MOZA", "category": "Bundle", "name": "AB6 Flight Simulator", "status": "verified", "verified_price": 369.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Bundle", "name": "AY210 FFB Yoke Bundle", "status": "unverified", "verified_price": null}, {"brand": "MOZA", "category": "Bundle", "name": "R3 Racing Bundle for PC", "status": "unverified", "verified_price": null}, {"brand": "MOZA", "category": "Bundle", "name": "R3 Racing Bundle for XBOX & PC", "status": "unverified", "verified_price": null}, {"brand": "MOZA", "category": "Bundle", "name": "R5 Racing Simulator Bundle", "status": "unverified", "verified_price": null}, {"brand": "MOZA", "category": "Bundle", "name": "R5 Trucking Bundle", "status": "unverified", "verified_price": null}, {"brand": "MOZA", "category": "Grip", "name": "MA3X Sidestick", "status": "unverified", "verified_price": null}, {"brand": "MOZA", "category": "Grip", "name": "MFY YOKE Grip", "status": "unverified", "verified_price": null}, {"brand": "MOZA", "category": "Grip", "name": "MH16 Flightstick", "status": "verified", "verified_price": 149.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Grip", "name": "MHG Flight Stick", "status": "unverified", "verified_price": null}, {"brand": "MOZA", "category": "Pedal", "name": "CRP2 Load Cell Pedals", "status": "unverified", "verified_price": null}, {"brand": "MOZA", "category": "Pedal", "name": "SRP2 Pedals", "status": "verified", "verified_price": 129.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Pedal", "name": "mBooster Active Pedal", "status": "verified", "verified_price": 759.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Pedal", "name": "mBooster Pedal Set", "status": "unverified", "verified_price": null}, {"brand": "MOZA", "category": "Rudder", "name": "MRP Rudder Pedals", "status": "verified", "verified_price": 319.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Steering Wheel", "name": "CS Pro Steering Wheel", "status": "verified", "verified_price": 329.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Steering Wheel", "name": "CS V2P Steering Wheel", "status": "verified", "verified_price": 229.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Steering Wheel", "name": "ESX Steering Wheel", "status": "unverified", "verified_price": null}, {"brand": "MOZA", "category": "Steering Wheel", "name": "FSR2 Formula Wheel", "status": "verified", "verified_price": 599.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Steering Wheel", "name": "GS V2P GT Wheel", "status": "verified", "verified_price": 339.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Steering Wheel", "name": "KS Pro Steering Wheel", "status": "verified", "verified_price": 329.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Steering Wheel", "name": "KS Steering Wheel", "status": "verified", "verified_price": 189.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Steering Wheel", "name": "Lamborghini Essenza SCV12", "status": "unverified", "verified_price": null}, {"brand": "MOZA", "category": "Steering Wheel", "name": "Lamborghini Revuelto", "status": "unverified", "verified_price": null}, {"brand": "MOZA", "category": "Steering Wheel", "name": "Porsche MISSION R SW", "status": "unverified", "verified_price": null}, {"brand": "MOZA", "category": "Steering Wheel", "name": "RS V2 Steering Wheel", "status": "verified", "verified_price": 339.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Steering Wheel", "name": "TSW Truck Wheel", "status": "verified", "verified_price": 229.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Steering Wheel", "name": "Vision GS Steering Wheel", "status": "verified", "verified_price": 699.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Throttle", "name": "MTLP Take-off Landing Panel", "status": "unverified", "verified_price": null}, {"brand": "MOZA", "category": "Throttle", "name": "MTP Throttle Panel", "status": "unverified", "verified_price": null}, {"brand": "MOZA", "category": "Throttle", "name": "MTQ Throttle Quadrant", "status": "verified", "verified_price": 199.0, "sources": ["https://us.mozaracing.com/collections/all"]}, {"brand": "MOZA", "category": "Wheel Base", "name": "R12 V2 Direct Drive (12Nm)", "status": "unverified", "verified_price": null}, {"brand": "MOZA", "category": "Wheel Base", "name": "R21 Ultra Direct Drive (21Nm)", "status": "unverified", "verified_price": null}, {"brand": "MOZA", "category": "Wheel Base", "name": "R25 Ultra True Torque (25Nm)", "status": "unverified", "verified_price": null}, {"brand": "MOZA", "category": "Wheel Base", "name": "R9 V3 Direct Drive (9Nm)", "status": "unverified", "verified_price": null}, {"brand": "PXN", "category": "Accessory", "name": "HB S Handbrake", "status": "verified", "verified_price": 85.99, "sources": ["https://us.e-pxn.com/collections/all"]}, {"brand": "PXN", "category": "Accessory", "name": "SF SH Shifter", "status": "unverified", "verified_price": null}, {"brand": "PXN", "category": "Base", "name": "NAVOS Yoke System (announced)", "status": "unverified", "verified_price": null}, {"brand": "PXN", "category": "Bundle", "name": "VD10+W CS R2 Bundle", "status": "unverified", "verified_price": null}, {"brand": "PXN", "category": "Bundle", "name": "VD6 Bundle", "status": "verified", "verified_price": 299.0, "sources": ["https://us.e-pxn.com/collections/all"]}, {"brand": "PXN", "category": "Grip", "name": "NAVOS Flight Stick (announced)", "status": "unverified", "verified_price": null}, {"brand": "PXN", "category": "Pedal", "name": "PD HM Pedals", "status": "verified", "verified_price": 79.99, "sources": ["https://us.e-pxn.com/collections/all"]}, {"brand": "PXN", "category": "Pedal", "name": "Vector X Pedals", "status": "unverified", "verified_price": null}, {"brand": "PXN", "category": "Steering Wheel", "name": "GT ONE Steering Wheel", "status": "verified", "verified_price": 199.0, "sources": ["https://us.e-pxn.com/collections/all"]}, {"brand": "PXN", "category": "Steering Wheel", "name": "W CS R2 Wheel", "status": "verified", "verified_price": 199.0, "sources": ["https://us.e-pxn.com/collections/all"]}, {"brand": "PXN", "category": "Steering Wheel", "name": "W DS R2 Wheel", "status": "verified", "verified_price": 159.0, "sources": ["https://us.e-pxn.com/collections/all"]}, {"brand": "PXN", "category": "Wheel Base", "name": "V10 Ultra Bundle", "status": "verified", "verified_price": 239.0, "sources": ["https://us.e-pxn.com/collections/all"]}, {"brand": "PXN", "category": "Wheel Base", "name": "V9 GEN2 Bundle", "status": "verified", "verified_price": 139.99, "sources": ["https://us.e-pxn.com/collections/all"]}, {"brand": "PXN", "category": "Wheel Base", "name": "VD10 Base (10Nm)", "status": "unverified", "verified_price": null}, {"brand": "PXN", "category": "Wheel Base", "name": "VD6 Base (6Nm)", "status": "unverified", "verified_price": null}, {"brand": "Simagic", "category": "Accessory", "name": "DS-8X Shifter", "status": "verified", "verified_price": 269.0, "sources": ["https://simagic.com/collections/all"]}, {"brand": "Simagic", "category": "Bundle", "name": "EVO Pro + FX Pro Bundle", "status": "unverified", "verified_price": null}, {"brand": "Simagic", "category": "Bundle", "name": "EVO Sport + GT Neo Bundle", "status": "verified", "verified_price": 568.0, "sources": ["https://simagic.com/collections/all"]}, {"brand": "Simagic", "category": "Pedal", "name": "P1000 Pedals", "status": "verified", "verified_price": 469.0, "sources": ["https://simagic.com/collections/all"]}, {"brand": "Simagic", "category": "Pedal", "name": "P500 Pedals", "status": "verified", "verified_price": 149.0, "sources": ["https://simagic.com/collections/all"]}, {"brand": "Simagic", "category": "Pedal", "name": "P700 Pedals (dual)", "status": "verified", "verified_price": 189.0, "sources": ["https://simagic.com/collections/all"]}, {"brand": "Simagic", "category": "Steering Wheel", "name": "FX EVO Steering Wheel", "status": "unverified", "verified_price": null}, {"brand": "Simagic", "category": "Steering Wheel", "name": "FX Pro Steering Wheel", "status": "verified", "verified_price": 499.0, "sources": ["https://simagic.com/collections/all"]}, {"brand": "Simagic", "category": "Steering Wheel", "name": "GT Neo Steering Wheel", "status": "verified", "verified_price": 209.0, "sources": ["https://simagic.com/collections/all"]}, {"brand": "Simagic", "category": "Wheel Base", "name": "Alpha EVO (12Nm)", "status": "verified", "verified_price": 519.0, "sources": ["https://simagic.com/collections/all"]}, {"brand": "Simagic", "category": "Wheel Base", "name": "Alpha EVO Pro (18Nm)", "status": "verified", "verified_price": 699.0, "sources": ["https://simagic.com/collections/all"]}, {"brand": "Simagic", "category": "Wheel Base", "name": "Alpha EVO Sport (9Nm)", "status": "verified", "verified_price": 399.0, "sources": ["https://simagic.com/collections/all"]}, {"brand": "Simagic", "category": "Wheel Base", "name": "Alpha EVO Ultra (28Nm)", "status": "verified", "verified_price": 969.0, "sources": ["https://simagic.com/collections/all"]}, {"brand": "Thermaltake", "category": "Bundle", "name": "G6 DD Wheel + Pedals Bundle", "status": "verified", "verified_price": 699.99, "sources": ["https://thermaltakeusa.com/collections/all"]}, {"brand": "Thermaltake", "category": "Pedal", "name": "XRP-L1 Loadcell Pedals", "status": "unverified", "verified_price": null}, {"brand": "Thermaltake", "category": "Steering Wheel", "name": "F100 Formula Wheel", "status": "verified", "verified_price": 229.99, "sources": ["https://thermaltakeusa.com/collections/all"]}, {"brand": "Thermaltake", "category": "Wheel Base", "name": "G6 Direct Drive Base (6Nm)", "status": "unverified", "verified_price": null}, {"brand": "Thermaltake", "category": "Wheel Base", "name": "GRB G15 DD Base (15Nm)", "status": "unverified", "verified_price": null}, {"brand": "Thrustmaster", "category": "Base", "name": "TCA Yoke Pack (Boeing)", "status": "unverified", "verified_price": null}, {"brand": "Thrustmaster", "category": "Bundle", "name": "T248 + T3PM Bundle", "status": "unverified", "verified_price": null}, {"brand": "Thrustmaster", "category": "Grip", "name": "T.16000M FCS Flight Pack", "status": "unverified", "verified_price": null}, {"brand": "Thrustmaster", "category": "Grip", "name": "T.Flight HOTAS X", "status": "unverified", "verified_price": null}, {"brand": "Thrustmaster", "category": "Grip", "name": "T16000M FCS Flight Stick", "status": "unverified", "verified_price": null}, {"brand": "Thrustmaster", "category": "Pedal", "name": "T-LCM Pedals", "status": "unverified", "verified_price": null}, {"brand": "Thrustmaster", "category": "Pedal", "name": "T3PM Pedals", "status": "unverified", "verified_price": null}, {"brand": "Thrustmaster", "category": "Rudder", "name": "TFRP Rudder Pedals", "status": "unverified", "verified_price": null}, {"brand": "Thrustmaster", "category": "Throttle", "name": "TCA Captain Pack (Airbus)", "status": "unverified", "verified_price": null}, {"brand": "Thrustmaster", "category": "Wheel Base", "name": "T-GT II (3.5Nm)", "status": "unverified", "verified_price": null}, {"brand": "Thrustmaster", "category": "Wheel Base", "name": "T128 (2Nm)", "status": "unverified", "verified_price": null}, {"brand": "Thrustmaster", "category": "Wheel Base", "name": "T248 (3Nm)", "status": "unverified", "verified_price": null}, {"brand": "Thrustmaster", "category": "Wheel Base", "name": "T300 RS GT (3.5Nm)", "status": "unverified", "verified_price": null}, {"brand": "Thrustmaster", "category": "Wheel Base", "name": "TX Racing Wheel (3.5Nm)", "status": "unverified", "verified_price": null}, {"brand": "VKB", "category": "Base", "name": "Gunfighter Mk.IV Base", "status": "unverified", "verified_price": null}, {"brand": "VKB", "category": "Grip", "name": "Gunfighter Mk.IV Grip", "status": "unverified", "verified_price": null}, {"brand": "VKB", "category": "Rudder", "name": "TKP-RP Rudders", "status": "unverified", "verified_price": null}, {"brand": "VKB", "category": "Throttle", "name": "STECS Mini Plus Throttle", "status": "unverified", "verified_price": null}, {"brand": "Virpil", "category": "Base", "name": "MongoosT-50CM3 Base", "status": "verified", "verified_price": 369.95, "sources": ["https://us.virpil-controls.com/products/mongoost-50cm3-base"]}, {"brand": "Virpil", "category": "Base", "name": "WarBRD-D Base", "status": "verified", "verified_price": 259.95, "sources": ["https://us.virpil-controls.com/products/warbrd-d-base"]}, {"brand": "Virpil", "category": "Grip", "name": "Alpha Prime Grip [L]", "status": "verified", "verified_price": 289.95, "sources": ["https://us.virpil-controls.com/products/constellation-alpha-prime-l"]}, {"brand": "Virpil", "category": "Grip", "name": "Alpha Prime Grip [R]", "status": "verified", "verified_price": 289.95, "sources": ["https://us.virpil-controls.com/products/constellation-alpha-prime-r"]}, {"brand": "Virpil", "category": "Throttle", "name": "CDT-VMAX Throttle", "status": "verified", "verified_price": 269.95, "sources": ["https://us.virpil-controls.com/products/cdt-vmax-throttle"]}, {"brand": "Virpil", "category": "Throttle", "name": "VMAX Prime Throttle", "status": "verified", "verified_price": 499.95, "sources": ["https://us.virpil-controls.com/products/vpc-vmax-prime-throttle"]}, {"brand": "Winwing", "category": "Base", "name": "Orion 2 HOTAS Base", "status": "unverified", "verified_price": null}, {"brand": "Winwing", "category": "Grip", "name": "F-16EX Grip", "status": "unverified", "verified_price": null}, {"brand": "Winwing", "category": "Throttle", "name": "Orion 2 Throttle", "status": "unverified", "verified_price": null}]};
