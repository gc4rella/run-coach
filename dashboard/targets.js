// Your targets. This is the only file you need to edit to make the page yours.
// Every number here belongs to a made-up runner. Paces are minutes per km as a
// decimal, so 5:45/km is 5.75.
window.TARGETS = {
  // Goal race, and the bigger race after it
  race: 'Lakeside Half',
  goalTime: '1:55',
  goalPace: 5.45,
  bigRace: 'Harbour Marathon',

  // Heart rate (bpm)
  refHr: 148,            // easy runs are compared at this heart rate
  easyHr: [138, 150],    // where easy runs should sit
  easyHrCap: 153,        // above this, an easy run is no longer easy
  easyRunMaxHr: 157,     // runs above this average are never counted as easy
  thresholdMinHr: 158,   // a "tempo" run below this average is counted as easy

  // Easy pace at refHr
  refPaceGoal: 5.75,     // where you want it to be on race day
  refPaceNear: 6.1,      // close enough to be encouraging

  // Volume (km)
  longRunKm: 14,         // a run this long counts as a long run
  longRunTarget: [17, 19],
  weeklyKm: [36, 42],

  // Recovery
  rhrNormal: [58, 63],   // your usual resting heart rate
  rhrLimit: 66,          // above this, no hard session that day
  hrvMin: 44,            // below this (ms), no hard session that day
  hrvBand: [46, 68],     // used until Garmin has worked out your balanced range
  sleepBand: [7, 8.5],   // hours a night

  // Form
  cadence: [166, 176],   // steps a minute
};
