# Filtro de mensagens COM (IOleMessageFilter) para a automação do Excel (2.2.13, 454).
# Quando o Excel está ocupado (atualizando dinâmica, outra instância interativa aberta na máquina), ele rejeita a chamada
# com RPC_E_CALL_REJECTED (0x80010001). Com o filtro registrado na thread STA do PowerShell, o COM repete a chamada
# rejeitada sozinho (a cada 100 ms, até 120 s) em vez de devolver o erro para o script. Medido na 454: 11 de 11 montagens
# falharam com o Excel interativo do usuário aberto; o `Tenta` não cobria toda chamada (ex.: gravação de fórmula).
# Uso: . (Join-Path $PSScriptRoot 'filtro_com.ps1'); Registrar-FiltroCOM  ...  Remover-FiltroCOM
if (-not ('FiltroMensagemCOM' -as [type])) {
    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;

[ComImport, Guid("00000016-0000-0000-C000-000000000046"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
public interface IOleMessageFilter {
    [PreserveSig] int HandleInComingCall(int dwCallType, IntPtr hTaskCaller, int dwTickCount, IntPtr lpInterfaceInfo);
    [PreserveSig] int RetryRejectedCall(IntPtr hTaskCallee, int dwTickCount, int dwRejectType);
    [PreserveSig] int MessagePending(IntPtr hTaskCallee, int dwTickCount, int dwPendingType);
}

public class FiltroMensagemCOM : IOleMessageFilter {
    [DllImport("Ole32.dll")]
    private static extern int CoRegisterMessageFilter(IOleMessageFilter novo, out IOleMessageFilter antigo);

    public static bool Registrar() {
        IOleMessageFilter antigo;
        return CoRegisterMessageFilter(new FiltroMensagemCOM(), out antigo) == 0;
    }
    public static void Remover() {
        IOleMessageFilter antigo;
        CoRegisterMessageFilter(null, out antigo);
    }
    int IOleMessageFilter.HandleInComingCall(int dwCallType, IntPtr hTaskCaller, int dwTickCount, IntPtr lpInterfaceInfo) {
        return 0;                                   // SERVERCALL_ISHANDLED
    }
    int IOleMessageFilter.RetryRejectedCall(IntPtr hTaskCallee, int dwTickCount, int dwRejectType) {
        if (dwRejectType == 2 && dwTickCount < 120000) return 100;   // SERVERCALL_RETRYLATER: repete em 100 ms
        return -1;                                  // desiste: o erro volta ao script
    }
    int IOleMessageFilter.MessagePending(IntPtr hTaskCallee, int dwTickCount, int dwPendingType) {
        return 2;                                   // PENDINGMSG_WAITDEFPROCESS
    }
}
'@
}

function Registrar-FiltroCOM {
    if ([Threading.Thread]::CurrentThread.ApartmentState -ne 'STA') { return $false }
    return [FiltroMensagemCOM]::Registrar()
}

function Remover-FiltroCOM { [FiltroMensagemCOM]::Remover() }
