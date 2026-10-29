# Gunakan image ASP.NET Core 10.0 sebagai base runtime
FROM mcr.microsoft.com/dotnet/aspnet:10.0 AS base
WORKDIR /app
EXPOSE 5170

# Gunakan SDK 10.0 untuk tahap build
FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build
WORKDIR /src

# Copy file .csproj dan restore dependencies
COPY ["starter.mcp.csproj", "./"]
RUN dotnet restore "starter.mcp.csproj"

# Copy seluruh source code dan build
COPY . .
WORKDIR "/src"
RUN dotnet build "starter.mcp.csproj" -c Release -o /app/build

# Publish aplikasi
FROM build AS publish
RUN dotnet publish "starter.mcp.csproj" -c Release -o /app/publish /p:UseAppHost=false

# Konfigurasi image final
FROM base AS final
WORKDIR /app
COPY --from=publish /app/publish .

# Port default HTTP mode
ENV ASPNETCORE_URLS=http://+:5170

# ENTRYPOINT menjalankan server dalam mode HTTP
ENTRYPOINT ["dotnet", "starter.mcp.dll", "--http"]
