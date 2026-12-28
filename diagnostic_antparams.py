import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
oDesktop.RestoreWindow()

oProject = oDesktop.GetActiveProject()
designs_list = oProject.GetTopDesignList()
oDesign = oProject.SetActiveDesign(designs_list[0])

oDesktop.AddMessage("", "", 0, "=== GetAntennaParameters('Setup_S28') ===")
try:
    oSolutions = oDesign.GetModule("Solutions")
    params = oSolutions.GetAntennaParameters("Setup_S28")
    oDesktop.AddMessage("", "", 0, "  Result type: " + str(type(params)))
    oDesktop.AddMessage("", "", 0, "  Result: " + str(params))
    
    # Try to iterate
    try:
        for i, item in enumerate(params):
            oDesktop.AddMessage("", "", 0, "  [" + str(i) + "] " + str(item))
    except:
        pass
        
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  Error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== GetAntennaParameters('Setup_S28 : Broad') ===")
try:
    params2 = oSolutions.GetAntennaParameters("Setup_S28 : Broad")
    oDesktop.AddMessage("", "", 0, "  Result: " + str(params2))
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  Error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== HasFields check ===")
try:
    hf = oSolutions.HasFields("Setup_S28")
    oDesktop.AddMessage("", "", 0, "  HasFields(Setup_S28): " + str(hf))
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  HasFields error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== GetAntennaParameters with other setups ===")
for sname in ["Setup_CP28", "Tune"]:
    try:
        p = oSolutions.GetAntennaParameters(sname)
        oDesktop.AddMessage("", "", 0, "  " + sname + ": " + str(p))
    except Exception as e:
        oDesktop.AddMessage("", "", 0, "  " + sname + " error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== DONE ===")
