using Microsoft.AspNetCore.Mvc;
using System.Collections.Generic;
using TurboVault.Models; // This connects to your DownloadTask file!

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
            return Ok(newTask);
        }

        [HttpGet]
        public IActionResult GetQueue() => Ok(_queue);
    }
}