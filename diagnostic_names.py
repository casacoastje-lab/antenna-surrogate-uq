import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
oDesktop.RestoreWindow()

oProject = oDesktop.GetActiveProject()
designs_list = oProject.GetTopDesignList()
oDesign = oProject.SetActiveDesign(designs_list[0])

oDesktop.AddMessage("", "", 0, "=== STEP 1: List Radiation children exactly ===")
try:
    rad = oDesign.GetChildObject("Radiation")
    rad_children = rad.GetChildNames()
    oDesktop.AddMessage("", "", 0, "  Radiation children: " + str(rad_children))
    for c in rad_children:
        oDesktop.AddMessage("", "", 0, "    - '" + c + "'")
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  Error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== STEP 2: List Results children ===")
try:
    res = oDesign.GetChildObject("Results")
    res_children = res.GetChildNames()
    oDesktop.AddMessage("", "", 0, "  Results children: " + str(res_children))
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  Error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== STEP 3: Try different solution names ===")
oSolutions = oDesign.GetModule("Solutions")

solution_names = [
    "Setup_S28",
    "Setup_S28 : Broad",
    "Setup_S28:Broad",
    "Setup_S28/Broad",
    "Setup_S28_Broad",
    "Setup_S28 (Broad)",
    "Setup_S28 - Broad",
]

for name in solution_names:
    try:
        p = oSolutions.GetAntennaParameters(name)
        oDesktop.AddMessage("", "", 0, "  OK: '" + name + "' -> " + str(p)[:300])
    except Exception as e:
        oDesktop.AddMessage("", "", 0, "  FAIL: '" + name + "'")

oDesktop.AddMessage("", "", 0, "=== STEP 4: Try CreateReport with different contexts ===")
oReport = oDesign.GetModule("ReportSetup")

# Try different context and solution name combinations
attempts = [
    ("Setup_S28 : Broad", "Infinite Sphere1"),
    ("Setup_S28 : Broad", "InfiniteSphere1"),
    ("Setup_S28", "Infinite Sphere1"),
    ("Setup_S28", "InfiniteSphere1"),
    ("Setup_S28 : Broad", "3D"),
    ("Setup_S28", "3D"),
]

for sol_name, context in attempts:
    try:
        report_name = "Test_" + sol_name.replace(" ", "").replace(":", "_") + "_" + context.replace(" ", "")
        oReport.CreateReport(
            report_name,
            "Far Fields",
            "Rectangular Plot",
            sol_name,
            ["Context:=", context],
            ["Freq:=", ["All"], "Theta:=", ["0deg"], "Phi:=", ["0deg"]],
            ["X Component:=", "Freq", "Y Component:=", ["dB(RealizedGainTotal)"]],
            []
        )
        oDesktop.AddMessage("", "", 0, "  OK: sol='" + sol_name + "' ctx='" + context + "'")
        
        # Try to export
        import os
        out = r"C:/Users/Administrator/Desktop/Antenna_Surrogate_UQ_ReferenceHASSANSIDE/data/raw/TEST_Gain.csv"
        oReport.ExportToFile(report_name, out)
        oDesktop.AddMessage("", "", 0, "  EXPORTED: " + out)
        break
        
    except Exception as e:
        oDesktop.AddMessage("", "", 0, "  FAIL: sol='" + sol_name + "' ctx='" + context + "' -> " + str(e)[:100])

oDesktop.AddMessage("", "", 0, "=== DONE ===")
