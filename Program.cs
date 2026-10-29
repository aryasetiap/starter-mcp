// ============================================================
// Starter MCP Server — Entry Point
// Dual transport: stdio (default) | HTTP/SSE (--http flag)
// ============================================================
using starter_mcp.Tools;
using starter_mcp.Prompts;
using Serilog;

var isHttpMode = args.Contains("--http");

// ------------------------------------------------------------------
// KRITIS UNTUK STDIO MCP: Redirect Console.Out ke stderr
// Memastikan hanya payload JSON protokol MCP yang masuk ke stdout.
// ------------------------------------------------------------------
if (!isHttpMode)
{
    Console.SetOut(Console.Error);
}

// ------------------------------------------------------------------
// Serilog: log ke stderr (Console.Error)
// ------------------------------------------------------------------
Log.Logger = new LoggerConfiguration()
    .MinimumLevel.Information()
    .WriteTo.TextWriter(
        Console.Error,
        outputTemplate: "[{Timestamp:HH:mm:ss} {Level:u3}] {Message:lj}{NewLine}{Exception}")
    .CreateLogger();

try
{
    if (isHttpMode)
        await RunHttpModeAsync(args);
    else
        await RunStdioModeAsync(args);
}
catch (Exception ex)
{
    Log.Fatal(ex, "MCP Server terminated unexpectedly");
    return 1;
}
finally
{
    await Log.CloseAndFlushAsync();
}

return 0;

// ------------------------------------------------------------------
// STDIO MODE — untuk Claude Desktop, VS Code, Cursor
// ------------------------------------------------------------------
static async Task RunStdioModeAsync(string[] args)
{
    var host = Host.CreateDefaultBuilder(args)
        .UseSerilog()
        .ConfigureAppConfiguration(config =>
        {
            config.SetBasePath(Directory.GetCurrentDirectory())
                  .AddJsonFile("appsettings.json", optional: false)
                  .AddJsonFile($"appsettings.{Environment.GetEnvironmentVariable("DOTNET_ENVIRONMENT") ?? "Production"}.json", optional: true)
                  .AddEnvironmentVariables();
        })
        .ConfigureServices((context, services) =>
        {
            RegisterServices(services, context.Configuration);

            // MCP Server dengan stdio transport
            services.AddMcpServer()
                    .WithStdioServerTransport()
                    .WithToolsFromAssembly(typeof(StarterTool).Assembly)
                    .WithPromptsFromAssembly(typeof(StarterPrompts).Assembly);
        })
        .Build();

    await host.RunAsync();
}

// ------------------------------------------------------------------
// HTTP/SSE MODE — untuk remote clients, Satu APBN Assistant API, testing
// ------------------------------------------------------------------
static async Task RunHttpModeAsync(string[] args)
{
    var builder = WebApplication.CreateBuilder(args);

    builder.Host.UseSerilog();
    builder.Configuration
           .AddJsonFile("appsettings.json", optional: false)
           .AddJsonFile($"appsettings.{builder.Environment.EnvironmentName}.json", optional: true)
           .AddEnvironmentVariables();

    builder.Services.AddHealthChecks();
    RegisterServices(builder.Services, builder.Configuration);

    // MCP Server dengan HTTP transport
    builder.Services.AddMcpServer()
                    .WithHttpTransport()
                    .WithToolsFromAssembly(typeof(StarterTool).Assembly)
                    .WithPromptsFromAssembly(typeof(StarterPrompts).Assembly);

    var app = builder.Build();

    // Health check endpoint (tanpa autentikasi, aman untuk container probes)
    app.MapHealthChecks("/healthz");
    
    // Auth Middleware: Memeriksa header API Key jika Mcp:ApiKey dikonfigurasi
    app.Use(async (context, next) =>
    {
        if (context.Request.Path.StartsWithSegments("/mcp"))
        {
            var config = context.RequestServices.GetRequiredService<IConfiguration>();
            var rawKey = config["Mcp:ApiKey"];
            var expectedKey = !string.IsNullOrEmpty(rawKey) ? ResolveEnvVars(rawKey) : null;
            
            if (!string.IsNullOrEmpty(expectedKey))
            {
                // Support multiple header conventions: X-MCP-Key, x-api-key, api-key, apikey, and Authorization: Bearer <key>
                string? providedKey = null;
                if (context.Request.Headers.TryGetValue("X-MCP-Key", out var v1)) providedKey = v1.ToString();
                else if (context.Request.Headers.TryGetValue("x-api-key", out var v2)) providedKey = v2.ToString();
                else if (context.Request.Headers.TryGetValue("api-key", out var v3)) providedKey = v3.ToString();
                else if (context.Request.Headers.TryGetValue("apikey", out var v4)) providedKey = v4.ToString();
                else if (context.Request.Headers.TryGetValue("Authorization", out var v5))
                {
                    var authStr = v5.ToString();
                    if (authStr.StartsWith("Bearer ", StringComparison.OrdinalIgnoreCase))
                        providedKey = authStr["Bearer ".Length..].Trim();
                }

                if (string.IsNullOrEmpty(providedKey) || providedKey != expectedKey)
                {
                    context.Response.StatusCode = StatusCodes.Status401Unauthorized;
                    await context.Response.WriteAsync("Unauthorized: Invalid MCP Api Key.");
                    return;
                }
            }
        }
        await next();
    });

    app.MapMcp("/mcp");

    var portArg = args.FirstOrDefault(a => a.StartsWith("--port="))?.Split('=')[1]
        ?? (Array.IndexOf(args, "--port") is int idx && idx >= 0 && idx < args.Length - 1 ? args[idx + 1] : null);

    var port = portArg
        ?? Environment.GetEnvironmentVariable("PORT")
        ?? Environment.GetEnvironmentVariable("MCP_PORT")
        ?? builder.Configuration["Mcp:Port"]
        ?? "5170";

    Log.Information("Starter MCP Server (HTTP mode) running on:");
    Log.Information("  → Local:   http://localhost:{Port}/mcp", port);
    Log.Information("  → Health:  http://localhost:{Port}/healthz", port);
    Log.Information("  → Network: http://0.0.0.0:{Port}/mcp", port);

    await app.RunAsync($"http://0.0.0.0:{port}");
}

// ------------------------------------------------------------------
// Shared DI registration
// ------------------------------------------------------------------
static void RegisterServices(IServiceCollection services, IConfiguration configuration)
{
    // Daftarkan service kustom Anda di sini:
    // Contoh:
    // services.AddHttpClient<MyExternalService>();
    // services.AddSingleton<MyVectorStoreService>();
}

// ------------------------------------------------------------------
// Helper: Resolve ${ENV_VAR:fallback} placeholders
// ------------------------------------------------------------------
static string ResolveEnvVars(string input)
{
    if (string.IsNullOrEmpty(input)) return input;
    return System.Text.RegularExpressions.Regex.Replace(input, @"\$\{([^}]+)\}", match =>
    {
        var parts = match.Groups[1].Value.Split(':', 2);
        var envValue = Environment.GetEnvironmentVariable(parts[0]);
        return !string.IsNullOrEmpty(envValue) ? envValue : (parts.Length > 1 ? parts[1] : string.Empty);
    });
}
