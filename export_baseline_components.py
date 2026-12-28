import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
oDesktop.RestoreWindow()

oProject = oDesktop.GetActiveProject()
designs_list = oProject.GetTopDesignList()
oDesign = oProject.SetActiveDesign(designs_list[0])

oReport = oDesign.GetModule("ReportSetup")
out_dir = r"C:/Users/Administrator/Desktop/Antenna_Surrogate_UQ_ReferenceHASSANSIDE/data/raw"
DESIGN_ID = "BASE-000-NOMINAL"

exports = [
    ("S11", DESIGN_ID + "_S11.csv"),
    ("final_PeakGain_2p4", DESIGN_ID + "_Gain24.csv"),
    ("final_PeakGain_5p8", DESIGN_ID + "_Gain58.csv"),
    ("final_RadEff_2p4", DESIGN_ID + "_Eff24.csv"),
    ("final_RadEff_5p8", DESIGN_ID + "_Eff58.csv"),
]

for report_name, filename in exports:
    try:
        filepath = out_dir + "/" + filename
        oReport.ExportToFile(report_name, filepath)
        oDesktop.AddMessage("", "", 0, "  EXPORTED: " + filename)
    except Exception as e:
        oDesktop.AddMessage("", "", 0, "  FAIL: " + report_name + " -> " + str(e)[:60])

oDesktop.AddMessage("", "", 0, "=== DONE ===")
