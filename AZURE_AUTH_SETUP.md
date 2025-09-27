# Azure Managed Identity Setup for Local Development

## 🔍 Issue Identified
Your Azure authentication is partially working, but you need proper permissions to access the Azure OpenAI resource.

## ✅ What's Working
- DefaultAzureCredential is initialized ✅
- Token acquisition is successful ✅
- Azure OpenAI client creation works ✅

## ❌ What Needs Fixing
- API call fails due to insufficient permissions
- Need proper role assignment on Azure OpenAI resource

## 🔧 Step-by-Step Fix

### 1. Authenticate with Azure CLI
Run this command in your terminal:
```bash
az login
```

If you have issues with browser authentication, use:
```bash
az login --use-device-code
```

### 2. Verify Your Authentication
Check which account you're logged in with:
```bash
az account show
```

Make sure you're using the correct subscription:
```bash
az account list --output table
az account set --subscription "your-subscription-id"
```

### 3. Assign Required Role to Your Account
You need the "Cognitive Services OpenAI User" role on your Azure OpenAI resource.

**Option A: Using Azure Portal**
1. Go to your Azure OpenAI resource in the Azure Portal
2. Click on "Access control (IAM)"
3. Click "Add" → "Add role assignment"
4. Select "Cognitive Services OpenAI User" role
5. Assign it to your user account

**Option B: Using Azure CLI**
```bash
# Get your user object ID
az ad signed-in-user show --query id -o tsv

# Assign the role (replace with your values)
az role assignment create \
  --role "Cognitive Services OpenAI User" \
  --assignee "your-user-object-id" \
  --scope "/subscriptions/your-subscription-id/resourceGroups/your-resource-group/providers/Microsoft.CognitiveServices/accounts/your-openai-resource-name"
```

### 4. Alternative: Use Service Principal (Recommended for Development)
Create a service principal with proper permissions:

```bash
# Create service principal
az ad sp create-for-rbac --name "TestWeaver-Dev" --role "Cognitive Services OpenAI User" --scopes "/subscriptions/your-subscription-id/resourceGroups/your-resource-group/providers/Microsoft.CognitiveServices/accounts/your-openai-resource-name"
```

This will output:
```json
{
  "appId": "your-client-id",
  "displayName": "TestWeaver-Dev",
  "password": "your-client-secret",
  "tenant": "your-tenant-id"
}
```

Then add these to your `.env` file:
```env
AZURE_CLIENT_ID=your-client-id
AZURE_CLIENT_SECRET=your-client-secret
AZURE_TENANT_ID=your-tenant-id
```

## 🧪 Test the Fix

After setting up authentication, run the test again:
```bash
python test_azure_auth_fixed.py
```

You should see:
- ✅ DefaultAzureCredential created successfully
- ✅ Token acquired successfully
- ✅ Azure OpenAI client created successfully
- ✅ Azure OpenAI API call successful!
- 🎉 All tests passed! Managed Identity is working correctly.

## 🚀 Run TestWeaver.AI

Once authentication is working, start the application:
```bash
python app.py
```

The application should now connect to Azure OpenAI instead of falling back to mock data.

## 🔍 Troubleshooting

### Common Issues:

1. **"No subscription found"**
   - Run: `az login` and select the correct subscription

2. **"Insufficient privileges"**
   - You need "Cognitive Services OpenAI User" role on the resource

3. **"Resource not found"**
   - Check your endpoint URL and deployment name in `.env`

4. **"Authentication failed"**
   - Try: `az logout` then `az login` again

### Debug Commands:
```bash
# Check current authentication
az account show

# List available subscriptions
az account list --output table

# Check role assignments
az role assignment list --assignee $(az ad signed-in-user show --query id -o tsv) --output table

# Test Azure OpenAI access
az cognitiveservices account show --name "your-openai-resource-name" --resource-group "your-resource-group"
```

## ✅ Success Indicators

When everything is working correctly, you'll see in the application logs:
```
✅ Azure OpenAI client initialized successfully with Managed Identity
🤖 Powered exclusively by Azure OpenAI with Managed Identity
🌐 Server starting on http://localhost:5000
```

And when generating scenarios, you'll see actual AI responses instead of fallback mock data.
