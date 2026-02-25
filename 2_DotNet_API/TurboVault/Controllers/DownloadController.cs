using Microsoft.AspNetCore.Mvc;
using System.Collections.Generic;
using System.Linq;
using TurboVault.Models;

namespace TurboVault.Controllers
{
    [ApiController]
    [Route("api/[controller]")]
    public class DownloadController : ControllerBase
    {
        private static List<DownloadTask> _queue = new List<DownloadTask>();

        [HttpPost]
        public IActionResult AddToQueue([FromBody] string url)
        {
            var newTask = new DownloadTask { OriginalUrl = url };
            _queue.Add(newTask);
            
            // We now return the FULL object so React knows the unique ID!
            return Ok(newTask); 
        }

        [HttpGet]
        public IActionResult GetQueue() => Ok(_queue);

        // 🆕 NEW ENDPOINT: Python calls this to update the progress bar
        [HttpPut("{id}/progress")]
        public IActionResult UpdateProgress(string id, [FromBody] int progress)
        {
            var task = _queue.FirstOrDefault(t => t.Id == id);
            if (task == null) return NotFound();

            task.Progress = progress;
            if (progress >= 100) task.Status = "Completed";
            else task.Status = "Downloading";

            return Ok(task);
        }
        // 🧹 THE ERASER: Clears finished downloads from the queue
        [HttpDelete("clear")]
        public IActionResult ClearCompleted()
        {
            // Removes any task where the Status is "Completed"
            _queue.RemoveAll(t => t.Status == "Completed");
            return Ok();
        }
    }
}