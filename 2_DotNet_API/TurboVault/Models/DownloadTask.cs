using System;

namespace TurboVault.Models
{
    public class DownloadTask
    {
        public string Id { get; set; } = Guid.NewGuid().ToString(); // Gives every download a unique tracking ID
        public string OriginalUrl { get; set; }
        public int Progress { get; set; } = 0; // Starts at 0%
        public string Status { get; set; } = "Queued";
    }
}