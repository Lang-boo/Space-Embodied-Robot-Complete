using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using System.Threading;
using SolidWorks.Interop.sldworks;

public static class SerEngineeringVisualV1ViewRefiner
{
    private static ISldWorks sw;
    private static string cadRoot;
    private static string evidenceDir;
    private static readonly StringBuilder log = new StringBuilder();

    public static string Run(string projectRoot)
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        CultureInfo.CurrentUICulture = CultureInfo.InvariantCulture;
        cadRoot = Path.Combine(
            projectRoot, "20_engineering", "cad",
            "Space_Embodied_Robot_CAD_V1_0");
        evidenceDir = Path.Combine(cadRoot, "evidence");
        log.Clear();

        sw = (ISldWorks)Activator.CreateInstance(
            Type.GetTypeFromProgID("SldWorks.Application"));
        sw.Visible = true;
        sw.CommandInProgress = true;
        log.AppendLine("VIEW_REFINEMENT|SER_ENGINEERING_VISUAL_V1_0");
        log.AppendLine("SOLIDWORKS_VERSION|" + sw.RevisionNumber());
        log.AppendLine(
            "RULE|NATIVE_ANNOTATIONS_HIDDEN|ANNOTATED_REVIEW_OVERLAY_REQUIRED");

        try
        {
            ExportMany(
                Path.Combine(
                    cadRoot, "Assembly",
                    "Space_Embodied_Robot_V1_0.SLDASM"),
                new[]
                {
                    new ExportRecord(
                        "01_whole_vehicle_isometric.bmp", 7),
                    new ExportRecord(
                        "02a_front_orthographic.bmp", 1),
                    new ExportRecord(
                        "02b_top_orthographic.bmp", 5),
                    new ExportRecord(
                        "02c_side_orthographic.bmp", 4),
                    new ExportRecord(
                        "07_solar_wings_deployed_reference.bmp", 5, 1),
                    new ExportRecord(
                        "09_evidence_state_colored_isometric.bmp", 8)
                });
            ExportMany(
                Path.Combine(
                    cadRoot, "10_Review_Overlays",
                    "Review_Exploded_V1_0.SLDASM"),
                new[]
                {
                    new ExportRecord(
                        "03_exploded_hierarchy_review.bmp", 7)
                });
            ExportMany(
                Path.Combine(
                    cadRoot, "10_Review_Overlays",
                    "Review_Three_Bay_Section_V1_0.SLDASM"),
                new[]
                {
                    new ExportRecord(
                        "04_three_bay_cutaway_review.bmp", 7)
                });
            ExportMany(
                Path.Combine(
                    cadRoot, "02_Robot_Mount",
                    "B601_Mount_Module_Visual.SLDASM"),
                new[]
                {
                    new ExportRecord(
                        "05_B601_mount_adapter_local.bmp", 7)
                });
            ExportMany(
                Path.Combine(
                    cadRoot, "03_B601_Visual",
                    "B601_Visual_Assembly.SLDASM"),
                new[]
                {
                    new ExportRecord(
                        "06_B601_link_joint_frame_q0.bmp", 7)
                });
            ExportMany(
                Path.Combine(
                    cadRoot, "10_Review_Overlays",
                    "Review_Safe_Display_V1_0.SLDASM"),
                new[]
                {
                    new ExportRecord(
                        "08_safe_display_proposal.bmp", 7)
                });
            ExportMany(
                Path.Combine(
                    cadRoot, "08_Target_Scene_Reference",
                    "Target_Scene_Reference.SLDASM"),
                new[]
                {
                    new ExportRecord(
                        "10_independent_target_scene.bmp", 7)
                });

            log.AppendLine("VIEW_COUNT|12");
            log.AppendLine("RESULT|PASS");
            File.WriteAllText(
                Path.Combine(evidenceDir, "view_refinement.log"),
                log.ToString(), new UTF8Encoding(false));
            return log.ToString();
        }
        finally
        {
            sw.CommandInProgress = false;
            sw.ExitApp();
            Thread.Sleep(1500);
        }
    }

    private static void ExportMany(
        string modelPath, IEnumerable<ExportRecord> records)
    {
        if (!File.Exists(modelPath))
        {
            throw new FileNotFoundException(
                "Review source missing", modelPath);
        }
        int errors = 0;
        int warnings = 0;
        IModelDoc2 doc = sw.OpenDoc6(
            modelPath, 2, 3, "", ref errors, ref warnings);
        if (doc == null || errors != 0)
        {
            throw new InvalidOperationException(
                "Review source open failed: " + modelPath +
                " errors=" + errors + " warnings=" + warnings);
        }

        doc.SetUserPreferenceToggle(31, false);
        doc.SetUserPreferenceToggle(35, false);
        doc.SetUserPreferenceToggle(575, false);

        foreach (ExportRecord record in records)
        {
            doc.ShowNamedView2("", record.StandardView);
            doc.ViewDisplayShaded();
            doc.ViewZoomtofit2();
            for (int i = 0; i < record.ZoomInSteps; i++)
            {
                doc.ViewZoomin();
            }
            doc.GraphicsRedraw2();
            string output = Path.Combine(evidenceDir, record.File);
            bool ok = doc.SaveBMP(output, 1800, 1100);
            log.AppendLine(
                "VIEW|" + record.File + "|" + (ok ? "PASS" : "FAIL"));
            if (!ok)
            {
                throw new InvalidOperationException(
                    "Refined review export failed: " + record.File);
            }
        }
        sw.CloseDoc(doc.GetTitle());
    }

    private static void RefineTopLevelNotes(IModelDoc2 doc)
    {
        object annotations = doc.Extension.GetAnnotations();
        int refined = 0;
        if (annotations is object[])
        {
            foreach (object value in (object[])annotations)
            {
                IAnnotation annotation = value as IAnnotation;
                if (annotation == null)
                {
                    continue;
                }
                INote note = annotation.GetSpecificAnnotation() as INote;
                if (note == null || !note.WatermarkNote)
                {
                    continue;
                }
                note.SetHeightInPoints(8);
                note.WatermarkTransparencyLevel = 0.40;
                refined++;
            }
        }
        log.AppendLine(
            "WATERMARK_REFINED|" + Path.GetFileName(doc.GetPathName()) +
            "|count=" + refined + "|height_pt=8|transparency=0.40");
    }

    private sealed class ExportRecord
    {
        public readonly string File;
        public readonly int StandardView;
        public readonly int ZoomInSteps;

        public ExportRecord(string file, int standardView)
            : this(file, standardView, 0)
        {
        }

        public ExportRecord(
            string file, int standardView, int zoomInSteps)
        {
            File = file;
            StandardView = standardView;
            ZoomInSteps = zoomInSteps;
        }
    }
}
