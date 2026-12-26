FROM mcr.microsoft.com/dotnet/sdk:8.0

ENV DOTNET_CLI_HOME=/tmp \
    DOTNET_NOLOGO=1 \
    DOTNET_SKIP_FIRST_TIME_EXPERIENCE=1 \
    DOTNET_CLI_TELEMETRY_OPTOUT=1 \
    DOTNET_EnableWriteXorExecute=0 \
    NUGET_PACKAGES=/opt/nuget

WORKDIR /opt/template
RUN printf '<Project Sdk="Microsoft.NET.Sdk">\n  <PropertyGroup>\n    <OutputType>Exe</OutputType>\n    <TargetFramework>net8.0</TargetFramework>\n    <ImplicitUsings>enable</ImplicitUsings>\n    <Nullable>enable</Nullable>\n  </PropertyGroup>\n</Project>\n' > Main.csproj \
 && printf 'Console.WriteLine("ok");\n' > Program.cs \
 && dotnet restore Main.csproj \
 && dotnet build Main.csproj -c Release --nologo \
 && mkdir -p /opt/nuget \
 && chmod -R a+rX /opt/nuget /opt/template

WORKDIR /app
CMD ["dotnet", "--info"]
