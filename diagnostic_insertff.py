import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
oDesktop.RestoreWindow()

oProject = oDesktop.GetActiveProject()
designs_list = oProject.GetTopDesignList()
oDesign = oProject.SetActiveDesign(designs_list[0])

oDesktop.AddMessage("", "", 0, "=== STEP 1: Explore InsertSetup ===")
oAnalysisSetup = oDesign.GetModule("AnalysisSetup")

# Try InsertSetup with far field type
try:
    # Method 1: InsertSetup with "FarField" type
    ff_data = [
        "NAME:InfiniteSphere1",
        "UseLocalCS:=", False,
        ["NAME:Theta",
            "Start:=", "0deg",
            "Stop:=", "180deg",
            "Step:=", "5deg"
        ],
        ["NAME:Phi",
            "Start:=", "0deg",
            "Stop:=", "360deg",
            "Step:=", "5deg"
        ]
    ]
    oAnalysisSetup.InsertSetup("FarField", ff_data)
    oDesktop.AddMessage("", "", 0, "  OK: InsertSetup('FarField') succeeded!")
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  InsertSetup('FarField') error: " + str(e))

# Try Method 2: Different data format
try:
    ff_data2 = [
        "NAME:InfiniteSphere1",
        "UseLocalCS:=", False,
        ["NAME:Theta",
            "Start:=", "0deg",
            "Stop:=", "180deg",
            "Step:=", "5deg"
        ],
        ["NAME:Phi",
            "Start:=", "0deg",
            "Stop:=", "360deg",
            "Step:=", "5deg"
        ]
    ]
    oAnalysisSetup.InsertSetup("Infinite Sphere", ff_data2)
    oDesktop.AddMessage("", "", 0, "  OK: InsertSetup('Infinite Sphere') succeeded!")
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  InsertSetup('Infinite Sphere') error: " + str(e))

# Try Method 3: Radiation setup
try:
    oAnalysisSetup.InsertSetup("Radiation", ff_data)
    oDesktop.AddMessage("", "", 0, "  OK: InsertSetup('Radiation') succeeded!")
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  InsertSetup('Radiation') error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== STEP 2: Check if setup was created ===")
try:
    setups = oAnalysisSetup.GetSetups()
    oDesktop.AddMessage("", "", 0, "  Current setups: " + str(setups))
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  Error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== STEP 3: Try GetSweeps to see solution names ===")
try:
    sweeps = oAnalysisSetup.GetSweeps("Setup_S28")
    oDesktop.AddMessage("", "", 0, "  Sweeps of Setup_S28: " + str(sweeps))
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  GetSweeps error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== STEP 4: Try GetAntennaParameters with different names ===")
oSolutions = oDesign.GetModule("Solutions")

# Try various naming conventions
test_names = [
    "Setup_S28",
    "Setup_S28 : Broad", 
    "Setup_S28:Broad",
    "Setup_S28/Broad",
    "Setup_S28_Broad",
    "Setup_S28 (Broad)",
]

for name in test_names:
    try:
        p = oSolutions.GetAntennaParameters(name)
        oDesktop.AddMessage("", "", 0, "  OK: '" + name + "' -> " + str(p)[:200])
    except Exception as e:
        oDesktop.AddMessage("", "", 0, "  FAIL: '" + name + "' -> " + str(e)[:100])

oDesktop.AddMessage("", "", 0, "=== STEP 5: List valid solution variations ===")
try:
    variations = oSolutions.GetAvailableVariations()
    oDesktop.AddMessage("", "", 0, "  Variations: " + str(variations))
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  Error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== DONE ===")
