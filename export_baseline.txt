import ScriptEnv
ScriptEnv.Initialize("Ansoft.ElectronicsDesktop")
oDesktop.RestoreWindow()

oProject = oDesktop.GetActiveProject()
oDesktop.AddMessage("", "", 0, "PROJECT: " + oProject.GetName())

designs = oProject.GetTopDesignList()
oDesktop.AddMessage("", "", 0, "NUMBER OF DESIGNS: " + str(len(designs)))
oDesign = oProject.SetActiveDesign(designs[0])
oDesktop.AddMessage("", "", 0, "ACTIVE DESIGN: " + oDesign.GetName())

rep = oDesign.GetModule("ReportSetup")
out_dir = r"C:/Users/Administrator/Desktop/Antenna_Surrogate_UQ_ReferenceHASSANSIDE/data/raw"

def try_export(report_name, report_type, display_type, solution_name, sim_ctx, point_set, expressions, filepath):
    try:
        rep.CreateReport(report_name, report_type, display_type, solution_name, sim_ctx, point_set, expressions, [])
        rep.ExportToFile(report_name, filepath)
        oDesktop.AddMessage("", "", 0, "EXPORTED: " + filepath)
        return True
    except Exception as e:
        oDesktop.AddMessage("", "", 0, "FAILED: " + filepath + " - " + str(e))
        return False

# Try Setup_S28 first (broad interpolating sweep 2-7 GHz)
solution_names = ["Setup_S28 : Sweep", "Setup_S28 : Broad", "Setup_CP28 : LB", "Setup_CP28 : HB", "Tune : Sweep"]
exported = False

for sol_name in solution_names:
    # Try S11 (Modal Solution Data)
    sim_ctx = ["Domain:=", "Sweep"]
    point_set = ["Freq:=", ["All"]]
    expressions = ["X Component:=", "Freq", "Y Component:=", ["dB(S(1,1))"]]
    if try_export("S11_export", "Modal Solution Data", "Rectangular Plot", sol_name, sim_ctx, point_set, expressions, out_dir + "/S11_raw.csv"):
        exported = True
        break

if not exported:
    oDesktop.AddMessage("", "", 0, "Could not export S11 from any setup")

# Try Gain (Far Fields)
exported = False
for sol_name in solution_names:
    sim_ctx = ["Context:=", "3D"]
    point_set = ["Freq:=", ["All"], "Theta:=", ["0deg"], "Phi:=", ["0deg"]]
    expressions = ["X Component:=", "Freq", "Y Component:=", ["dB(RealizedGainTotal)"]]
    if try_export("Gain_export", "Far Fields", "Rectangular Plot", sol_name, sim_ctx, point_set, expressions, out_dir + "/Gain_raw.csv"):
        exported = True
        break

if not exported:
    oDesktop.AddMessage("", "", 0, "Could not export Gain from any setup")

# Try Efficiency (Far Fields)
exported = False
for sol_name in solution_names:
    sim_ctx = ["Context:=", "3D"]
    point_set = ["Freq:=", ["All"], "Theta:=", ["0deg"], "Phi:=", ["0deg"]]
    expressions = ["X Component:=", "Freq", "Y Component:=", ["RadiationEfficiency"]]
    if try_export("Eff_export", "Far Fields", "Rectangular Plot", sol_name, sim_ctx, point_set, expressions, out_dir + "/Eff_raw.csv"):
        exported = True
        break

if not exported:
    oDesktop.AddMessage("", "", 0, "Could not export Efficiency from any setup")

oDesktop.AddMessage("", "", 0, "Export script complete. Check data/raw/ folder.")