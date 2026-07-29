using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text;

public static class SerEngineeringVisualV1ViewAnnotator
{
    private const int CanvasWidth = 1920;
    private const int CanvasHeight = 1080;
    private const int HeaderHeight = 78;
    private const int FooterHeight = 54;
    private const int SidebarWidth = 430;

    public static string Run(string projectRoot)
    {
        CultureInfo.CurrentCulture = CultureInfo.InvariantCulture;
        CultureInfo.CurrentUICulture = CultureInfo.InvariantCulture;

        string evidenceDir = Path.Combine(
            projectRoot, "20_engineering", "cad",
            "Space_Embodied_Robot_CAD_V1_0", "evidence");
        string outputDir = Path.Combine(evidenceDir, "annotated");
        Directory.CreateDirectory(outputDir);

        ReviewSpec[] specs =
        {
            new ReviewSpec(
                "A4-VIEW-01", "01_whole_vehicle_isometric.bmp",
                "01_whole_vehicle_isometric_annotated.png",
                "WHOLE VEHICLE — ISOMETRIC",
                new[]
                {
                    "Structured 12U service bus",
                    "B601 visual reconstruction at q=0",
                    "F_L / F_R deployed-reference panels",
                    "Active assembly excludes target"
                }),
            new ReviewSpec(
                "A4-VIEW-02-FRONT", "02a_front_orthographic.bmp",
                "02a_front_orthographic_annotated.png",
                "FRONT ORTHOGRAPHIC",
                new[]
                {
                    "View axis: FRONT",
                    "Task face and robot mount",
                    "S / M / A0 reference chain",
                    "No physical TCP or contact surface"
                }),
            new ReviewSpec(
                "A4-VIEW-02-TOP", "02b_top_orthographic.bmp",
                "02b_top_orthographic_annotated.png",
                "TOP ORTHOGRAPHIC",
                new[]
                {
                    "View axis: TOP",
                    "Three-bay body layout",
                    "F_L / F_R deployed reference",
                    "No deployment qualification"
                }),
            new ReviewSpec(
                "A4-VIEW-02-SIDE", "02c_side_orthographic.bmp",
                "02c_side_orthographic_annotated.png",
                "RIGHT-SIDE ORTHOGRAPHIC",
                new[]
                {
                    "View axis: RIGHT SIDE",
                    "Rear / middle / front bay sequence",
                    "Centerline task-face arm",
                    "q=0 visual pose only"
                }),
            new ReviewSpec(
                "A4-VIEW-03", "03_exploded_hierarchy_review.bmp",
                "03_exploded_hierarchy_review_annotated.png",
                "EXPLODED HIERARCHY — REVIEW ONLY",
                new[]
                {
                    "primary_structure",
                    "robot_mount_module",
                    "arm_b601_visual_reconstruction",
                    "solar_panel_left / solar_panel_right",
                    "sensor_semantic_reference",
                    "rear_service_visual"
                }),
            new ReviewSpec(
                "A4-VIEW-04", "04_three_bay_cutaway_review.bmp",
                "04_three_bay_cutaway_review_annotated.png",
                "THREE-BAY CUTAWAY",
                new[]
                {
                    "REAR BAY — service placeholders",
                    "MIDDLE BAY — compute / power placeholders",
                    "FRONT BAY — task face and mount",
                    "Placeholders are not BOM or mass authority"
                }),
            new ReviewSpec(
                "A4-VIEW-05", "05_B601_mount_adapter_local.bmp",
                "05_B601_mount_adapter_local_annotated.png",
                "B601 MOUNT ADAPTER — LOCAL",
                new[]
                {
                    "Frame M",
                    "160 mm plate / boss: evidence geometry",
                    "Ribs / cable route: design proposal",
                    "No strength or manufacturing authority"
                }),
            new ReviewSpec(
                "A4-VIEW-06", "06_B601_link_joint_frame_q0.bmp",
                "06_B601_link_joint_frame_q0_annotated.png",
                "B601 LINK / JOINT / FRAME OVERLAY — q=0",
                new[]
                {
                    "LINK IDS: base_link, link1–link6",
                    "gripper_link, gripper_left, gripper_right",
                    "JOINTS: 6R + 1 fixed + 2 prismatic",
                    "FRAMES: S > M > A0 > G > E_virtual",
                    "physical TCP / contact: DISABLED"
                }),
            new ReviewSpec(
                "A4-VIEW-07", "07_solar_wings_deployed_reference.bmp",
                "07_solar_wings_deployed_reference_annotated.png",
                "SOLAR WINGS — DEPLOYED REFERENCE",
                new[]
                {
                    "F_L — left panel reference",
                    "F_R — right panel reference",
                    "Deployed reference is evidence-bound",
                    "Hinge / lock / release hardware: UNKNOWN",
                    "No deployment validation"
                }),
            new ReviewSpec(
                "A4-VIEW-08", "08_safe_display_proposal.bmp",
                "08_safe_display_proposal_annotated.png",
                "SAFE DISPLAY PROPOSAL",
                new[]
                {
                    "Display configuration only",
                    "Not launch configuration",
                    "Not a stowage qualification",
                    "No deployment or flight claim"
                }),
            new ReviewSpec(
                "A4-VIEW-09", "09_evidence_state_colored_isometric.bmp",
                "09_evidence_state_colored_isometric_annotated.png",
                "EVIDENCE-STATE COLOR REVIEW",
                new[]
                {
                    "EVIDENCE_BOUND|0B234A",
                    "DESIGN_PROPOSAL|00A6B2",
                    "UNKNOWN_BLOCKED|E88920",
                    "EXCLUDED|777777"
                },
                true),
            new ReviewSpec(
                "A4-VIEW-10", "10_independent_target_scene.bmp",
                "10_independent_target_scene_annotated.png",
                "INDEPENDENT TARGET SCENE",
                new[]
                {
                    "Target is EXCLUDED from active assembly",
                    "Independent static scene placement",
                    "NO MATE / NO CONTACT / NO RIGID LOCK",
                    "NO AUTONOMOUS CAPTURE CLAIM"
                })
        };

        foreach (ReviewSpec spec in specs)
        {
            string source = Path.Combine(evidenceDir, spec.Source);
            if (!File.Exists(source))
            {
                throw new FileNotFoundException(
                    "Native review view missing", source);
            }
            string output = Path.Combine(outputDir, spec.Output);
            Render(source, output, spec);
        }

        StringBuilder manifest = new StringBuilder();
        manifest.AppendLine(
            "view_id,source_native_file,annotated_file,bytes,sha256," +
            "title,claim_scope");
        foreach (ReviewSpec spec in specs)
        {
            string output = Path.Combine(outputDir, spec.Output);
            FileInfo info = new FileInfo(output);
            manifest.AppendLine(
                Csv(spec.Id) + "," + Csv(spec.Source) + "," +
                Csv("annotated/" + spec.Output) + "," +
                info.Length.ToString(CultureInfo.InvariantCulture) + "," +
                Sha256(output) + "," + Csv(spec.Title) + "," +
                Csv("ENGINEERING_VISUAL_ONLY|NON_FLIGHT|NO_DYNAMICS|" +
                    "NO_CONTROL|NO_VLA|NOT_VENDOR_EXACT_CAD"));
        }
        string manifestPath = Path.Combine(
            evidenceDir, "annotated_review_view_manifest.csv");
        File.WriteAllText(
            manifestPath, manifest.ToString(), new UTF8Encoding(false));

        int unique = specs.Select(
            x => Sha256(Path.Combine(outputDir, x.Output)))
            .Distinct(StringComparer.OrdinalIgnoreCase).Count();
        if (unique != specs.Length)
        {
            throw new InvalidOperationException(
                "Annotated review images are not byte-unique");
        }

        string result =
            "RESULT|ANNOTATED_REVIEW_VIEWS_CREATED" +
            System.Environment.NewLine +
            "VIEW_COUNT|" + specs.Length +
            System.Environment.NewLine +
            "UNIQUE_HASH_COUNT|" + unique +
            System.Environment.NewLine +
            "SOURCE_GEOMETRY_MUTATED|FALSE" +
            System.Environment.NewLine;
        File.WriteAllText(
            Path.Combine(evidenceDir, "annotated_view_generation.log"),
            result, new UTF8Encoding(false));
        return result;
    }

    private static void Render(
        string sourcePath, string outputPath, ReviewSpec spec)
    {
        using (Image source = Image.FromFile(sourcePath))
        using (Bitmap canvas = new Bitmap(
            CanvasWidth, CanvasHeight, PixelFormat.Format24bppRgb))
        using (Graphics graphics = Graphics.FromImage(canvas))
        using (Font titleFont = new Font(
            "Segoe UI Semibold", 24, FontStyle.Bold, GraphicsUnit.Pixel))
        using (Font idFont = new Font(
            "Consolas", 17, FontStyle.Bold, GraphicsUnit.Pixel))
        using (Font bodyFont = new Font(
            "Segoe UI", 19, FontStyle.Regular, GraphicsUnit.Pixel))
        using (Font bodyBold = new Font(
            "Segoe UI Semibold", 19, FontStyle.Bold, GraphicsUnit.Pixel))
        using (Font footerFont = new Font(
            "Segoe UI Semibold", 16, FontStyle.Bold, GraphicsUnit.Pixel))
        {
            graphics.SmoothingMode = SmoothingMode.HighQuality;
            graphics.InterpolationMode =
                InterpolationMode.HighQualityBicubic;
            graphics.PixelOffsetMode = PixelOffsetMode.HighQuality;
            graphics.Clear(Color.FromArgb(242, 246, 251));

            using (Brush header = new SolidBrush(
                Color.FromArgb(11, 35, 74)))
            {
                graphics.FillRectangle(
                    header, 0, 0, CanvasWidth, HeaderHeight);
            }
            graphics.DrawString(
                spec.Title, titleFont, Brushes.White,
                new PointF(28, 21));
            graphics.DrawString(
                spec.Id, idFont, Brushes.LightCyan,
                new PointF(CanvasWidth - 275, 26));

            int modelWidth = CanvasWidth - SidebarWidth;
            int modelHeight = CanvasHeight - HeaderHeight - FooterHeight;
            Rectangle modelArea = new Rectangle(
                0, HeaderHeight, modelWidth, modelHeight);
            DrawImageContained(graphics, source, modelArea);

            Rectangle sidebar = new Rectangle(
                modelWidth, HeaderHeight,
                SidebarWidth, modelHeight);
            using (Brush panel = new SolidBrush(Color.White))
            using (Pen border = new Pen(Color.FromArgb(190, 202, 218), 1))
            {
                graphics.FillRectangle(panel, sidebar);
                graphics.DrawRectangle(border, sidebar);
            }

            float y = HeaderHeight + 28;
            graphics.DrawString(
                "REVIEW LEGEND", bodyBold,
                new SolidBrush(Color.FromArgb(11, 35, 74)),
                new PointF(modelWidth + 24, y));
            y += 45;

            foreach (string item in spec.Items)
            {
                if (spec.ColorLegend && item.Contains("|"))
                {
                    string[] fields = item.Split('|');
                    Color color = ColorTranslator.FromHtml("#" + fields[1]);
                    using (Brush swatch = new SolidBrush(color))
                    {
                        graphics.FillRectangle(
                            swatch, modelWidth + 26, y + 2, 22, 22);
                    }
                    graphics.DrawString(
                        fields[0], bodyFont, Brushes.Black,
                        new RectangleF(
                            modelWidth + 60, y,
                            SidebarWidth - 80, 52));
                    y += 52;
                }
                else
                {
                    using (Brush bullet = new SolidBrush(
                        Color.FromArgb(0, 126, 167)))
                    {
                        graphics.FillEllipse(
                            bullet, modelWidth + 28, y + 8, 9, 9);
                    }
                    SizeF size = graphics.MeasureString(
                        item, bodyFont, SidebarWidth - 75);
                    graphics.DrawString(
                        item, bodyFont, Brushes.Black,
                        new RectangleF(
                            modelWidth + 52, y,
                            SidebarWidth - 72,
                            Math.Max(48, size.Height + 6)));
                    y += Math.Max(54, size.Height + 12);
                }
            }

            y = Math.Max(y + 18, CanvasHeight - FooterHeight - 185);
            using (Brush warning = new SolidBrush(
                Color.FromArgb(255, 247, 225)))
            using (Pen warningBorder = new Pen(
                Color.FromArgb(232, 137, 32), 2))
            {
                RectangleF warningBox = new RectangleF(
                    modelWidth + 22, y,
                    SidebarWidth - 44, 145);
                graphics.FillRectangle(warning, warningBox);
                graphics.DrawRectangle(
                    warningBorder,
                    warningBox.X, warningBox.Y,
                    warningBox.Width, warningBox.Height);
                graphics.DrawString(
                    "CLAIM LIMIT",
                    bodyBold,
                    new SolidBrush(Color.FromArgb(125, 67, 0)),
                    new PointF(warningBox.X + 14, warningBox.Y + 12));
                graphics.DrawString(
                    "Engineering visual only.\n" +
                    "No flight, dynamics, control,\n" +
                    "perception or VLA authority.",
                    bodyFont, Brushes.Black,
                    new RectangleF(
                        warningBox.X + 14, warningBox.Y + 43,
                        warningBox.Width - 28, 92));
            }

            using (Brush footer = new SolidBrush(
                Color.FromArgb(232, 137, 32)))
            {
                graphics.FillRectangle(
                    footer, 0, CanvasHeight - FooterHeight,
                    CanvasWidth, FooterHeight);
            }
            graphics.DrawString(
                "ENGINEERING VISUAL ONLY  |  NON-FLIGHT  |  " +
                "NO DYNAMICS / CONTROL / VLA  |  NOT VENDOR-EXACT CAD",
                footerFont, Brushes.Black,
                new PointF(28, CanvasHeight - FooterHeight + 16));

            Directory.CreateDirectory(Path.GetDirectoryName(outputPath));
            canvas.Save(outputPath, ImageFormat.Png);
        }
    }

    private static void DrawImageContained(
        Graphics graphics, Image image, Rectangle area)
    {
        double scale = Math.Min(
            (double)area.Width / image.Width,
            (double)area.Height / image.Height);
        int width = (int)Math.Round(image.Width * scale);
        int height = (int)Math.Round(image.Height * scale);
        int x = area.X + (area.Width - width) / 2;
        int y = area.Y + (area.Height - height) / 2;
        graphics.DrawImage(
            image, new Rectangle(x, y, width, height),
            0, 0, image.Width, image.Height,
            GraphicsUnit.Pixel);
    }

    private static string Sha256(string path)
    {
        using (SHA256 algorithm = SHA256.Create())
        using (FileStream stream = File.OpenRead(path))
        {
            return BitConverter.ToString(algorithm.ComputeHash(stream))
                .Replace("-", "").ToLowerInvariant();
        }
    }

    private static string Csv(string value)
    {
        return "\"" + value.Replace("\"", "\"\"") + "\"";
    }

    private sealed class ReviewSpec
    {
        public readonly string Id;
        public readonly string Source;
        public readonly string Output;
        public readonly string Title;
        public readonly string[] Items;
        public readonly bool ColorLegend;

        public ReviewSpec(
            string id, string source, string output,
            string title, string[] items, bool colorLegend = false)
        {
            Id = id;
            Source = source;
            Output = output;
            Title = title;
            Items = items;
            ColorLegend = colorLegend;
        }
    }
}
