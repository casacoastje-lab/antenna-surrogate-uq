import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
oDesktop.RestoreWindow()

oProject = oDesktop.GetActiveProject()
designs_list = oProject.GetTopDesignList()
oDesign = oProject.SetActiveDesign(designs_list[0])

oDesktop.AddMessage("", "", 0, "=== Check if Far Field setup exists ===")

# Check via GetChildNames
try:
    children = oDesign.GetChildNames()
    oDesktop.AddMessage("", "", 0, "  Design children: " + str(children))
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  GetChildNames error: " + str(e))

# Check BoundarySetup for radiation
try:
    oBoundary = oDesign.GetModule("BoundarySetup")
    boundaries = oBoundary.GetBoundaries()
    oDesktop.AddMessage("", "", 0, "  Boundaries: " + str(boundaries))
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  GetBoundaries error: " + str(e))

# Try GetAntennaParameters again
try:
    oSolutions = oDesign.GetModule("Solutions")
    params = oSolutions.GetAntennaParameters("Setup_S28")
    oDesktop.AddMessage("", "", 0, "  GetAntennaParameters SUCCESS: " + str(params))
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  GetAntennaParameters error: " + str(e))

# Try creating Far Fields report
try:
    oReport = oDesign.GetModule("ReportSetup")
    oReport.CreateReport(
        "GainCheck",
        "Far Fields",
        "Rectangular Plot",
        "Setup_S28 : Broad",
        ["Context:=", "InfiniteSphere1"],
        ["Freq:=", ["All"], "Theta:=", ["0deg"], "Phi:=", ["0deg"]],
        ["X Component:=", "Freq", "Y Component:=", ["dB(RealizedGainTotal)"]],
        []
    )
    oDesktop.AddMessage("", "", 0, "  Far Fields report created OK!")
    
    # Export it
    import os
    out = r"C:/Users/Administrator/Desktop/Antenna_Surrogate_UQ_ReferenceHASSANSIDE/data/raw/BASE-000-NOMINAL_Gain.csv"
    oReport.ExportToFile("GainCheck", out)
    oDesktop.AddMessage("", "", 0, "  Exported: " + out)
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  CreateReport/Export error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== DONE ===")
