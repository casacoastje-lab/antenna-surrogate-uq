import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
oDesktop.RestoreWindow()

oProject = oDesktop.GetActiveProject()
designs_list = oProject.GetTopDesignList()
oDesign = oProject.SetActiveDesign(designs_list[0])

oDesktop.AddMessage("", "", 0, "=== DIAGNOSTIC: Available modules ===")

# Try different module names
module_names = [
    "AnalysisSetup",
    "FarFieldSetup", 
    "FarFieldsSetup",
    "Radiation",
    "Results",
    "ReportSetup",
    "BoundarySetup",
    "MeshSetup",
    "Optimetrics",
    "Solutions",
]

for name in module_names:
    try:
        mod = oDesign.GetModule(name)
        oDesktop.AddMessage("", "", 0, "  OK: " + name + " -> " + str(type(mod)))
        # Try to list methods
        try:
            methods = [m for m in dir(mod) if not m.startswith('_')]
            oDesktop.AddMessage("", "", 0, "    Methods: " + ", ".join(methods[:20]))
        except:
            pass
    except Exception as e:
        oDesktop.AddMessage("", "", 0, "  FAIL: " + name + " -> " + str(e))

oDesktop.AddMessage("", "", 0, "=== DIAGNOSTIC: Setup analysis ===")
try:
    setups = oDesign.GetSetups()
    oDesktop.AddMessage("", "", 0, "Setups: " + str(setups))
except Exception as e:
    oDesktop.AddMessage("", "", 0, "GetSetups error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== DIAGNOSTIC: Solution setups ===")
try:
    # Try to get solution setup details
    setup_names = oDesign.GetSetups()
    for sname in setup_names:
        oDesktop.AddMessage("", "", 0, "  Setup: " + sname)
        try:
            setup = oDesign.GetSetup(sname)
            # Check for far field properties
            props = setup.GetProperties()
            oDesktop.AddMessage("", "", 0, "    Properties: " + str(props))
        except Exception as e:
            oDesktop.AddMessage("", "", 0, "    Error: " + str(e))
except Exception as e:
    oDesktop.AddMessage("", "", 0, "Error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== DIAGNOSTIC DONE ===")
