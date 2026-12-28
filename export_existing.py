import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
oDesktop.RestoreWindow()

oProject = oDesktop.GetActiveProject()
designs_list = oProject.GetTopDesignList()
oDesign = oProject.SetActiveDesign(designs_list[0])

oDesktop.AddMessage("", "", 0, "=== STEP 1: List all existing reports ===")
oReport = oDesign.GetModule("ReportSetup")

# Get existing reports from Results folder
res = oDesign.GetChildObject("Results")
reports = res.GetChildNames()
oDesktop.AddMessage("", "", 0, "  Reports: " + str(reports))

oDesktop.AddMessage("", "", 0, "=== STEP 2: Try to export existing reports ===")
import os
out_dir = r"C:/Users/Administrator/Desktop/Antenna_Surrogate_UQ_ReferenceHASSANSIDE/data/raw"

# Try to export each report
for rpt in reports:
    try:
        # Try different export methods
        out_file = os.path.join(out_dir, "EXPORT_" + rpt + ".csv")
        oReport.ExportToFile(rpt, out_file)
        oDesktop.AddMessage("", "", 0, "  EXPORTED: " + rpt + " -> " + out_file)
    except Exception as e:
        oDesktop.AddMessage("", "", 0, "  FAIL: " + rpt + " -> " + str(e)[:80])

oDesktop.AddMessage("", "", 0, "=== STEP 3: Check if solution exists ===")
try:
    oSolutions = oDesign.GetModule("Solutions")
    
    # Try GetAvailableVariations
    try:
        variations = oSolutions.GetAvailableVariations("Setup_S28")
        oDesktop.AddMessage("", "", 0, "  Variations for Setup_S28: " + str(variations))
    except Exception as e:
        oDesktop.AddMessage("", "", 0, "  GetAvailableVariations error: " + str(e))
    
    # Try HasMatrixData
    try:
        has = oSolutions.HasMatrixData("Setup_S28", "")
        oDesktop.AddMessage("", "", 0, "  HasMatrixData(Setup_S28): " + str(has))
    except Exception as e:
        oDesktop.AddMessage("", "", 0, "  HasMatrixData error: " + str(e))
        
except Exception as e:
    oDesktop.AddMessage("", "", 0, "  Error: " + str(e))

oDesktop.AddMessage("", "", 0, "=== DONE ===")
