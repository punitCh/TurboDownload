using System.ComponentModel.DataAnnotations;

namespace TurboVault.Models {
    public class DownloadTask {
        [Key]
        public string FileId { get; set; } = "DL-" + Guid.NewGuid().ToString().Substring(0, 5);
        public string OriginalUrl { get; set; } = string.Empty;
        public string FileName { get; set; } = "Analyzing...";
        public string FileType { get; set; } = "Unknown"; // .apk, .zip, etc.
        public long FileSize { get; set; }
        public int Progress { get; set; } = 0;
        public string Status { get; set; } = "Queued"; // Queued, Downloading, Completed
    }
}