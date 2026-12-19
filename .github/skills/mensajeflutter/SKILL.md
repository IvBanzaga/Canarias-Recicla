---
name: mensajeflutter
description: mensajeFlutter
disable-model-invocation: true
---
# Contexto del Proyecto - Calculadora IMC Flutter

## 📱 Información del Proyecto
**Nombre**: IMC Calculator  
**Tecnología**: Flutter/Dart  
**Propósito**: Aplicación móvil para calcular el Índice de Masa Corporal  
**Estado**: En desarrollo  

## 🏗️ Arquitectura del Proyecto

### Estructura de Directorios
```
lib/
├── core/                    # Configuraciones globales
│   ├── app_colors.dart     # Paleta de colores del proyecto
│   └── text_styles.dart    # Estilos de texto centralizados
├── components/             # Widgets reutilizables
│   └── gender_selector.dart # Selector de género (Hombre/Mujer)
├── screens/               # Pantallas principales
└── main.dart             # Punto de entrada de la aplicación

assets/
└── images/               # Recursos gráficos
    ├── male.png         # Icono masculino
    └── female.png       # Icono femenino
```

## 🎨 Sistema de Diseño

### Colores (AppColors)
- **Primary**: Color principal de la marca
- **OnPrimary**: Texto sobre color principal
- **OnBackground**: Texto sobre fondo
- **Background**: Color de fondo principal

### Tipografía (TextStyles)
- **title**: Títulos principales (20px, bold, primary)
- **bodyText**: Texto principal (20px, primary)
- **body**: Texto general (16px, onBackground)
- **button**: Texto de botones (18px, bold, onPrimary)
- **label**: Etiquetas (14px, onBackground)

## 🧩 Componentes Principales

### GenderSelector
- **Ubicación**: `lib/components/gender_selector.dart`
- **Propósito**: Permitir selección entre Hombre y Mujer
- **Estado**: `String? selectedGender`
- **UI**: Row con dos Column (imágenes + texto)

### Funcionalidades Planificadas
1. **Entrada de datos**: Peso, altura, edad
2. **Cálculo IMC**: Fórmula peso/(altura²)
3. **Resultado visual**: Categorización del IMC
4. **Histórico**: Guardar cálculos anteriores

## 🔧 Configuración Técnica

### Dependencias Principales
- `flutter/material.dart` - Framework UI
- Gestión de estado: StatefulWidget (por ahora)

### Convenciones de Código
- **Idioma**: Comentarios y textos en español
- **Formato**: 2 espacios de indentación
- **Naming**: camelCase para variables, PascalCase para clases
- **Imports**: Material primero, luego dependencias locales

## 🎯 Objetivos de UX/UI
- **Simplicidad**: Interfaz intuitiva y limpia
- **Accesibilidad**: Textos descriptivos y navegación clara
- **Consistencia**: Uso uniforme de colores y tipografías
- **Responsive**: Adaptable a diferentes tamaños de pantalla

## 🚀 Estado Actual del Desarrollo
- ✅ Estructura básica de proyecto
- ✅ Sistema de colores implementado
- ✅ Sistema de tipografías implementado
- ✅ Componente GenderSelector en progreso
- ⏳ Pantalla principal en desarrollo
- ⏳ Lógica de cálculo IMC pendiente

## 📝 Notas Importantes
- **Hot Reload**: Aprovechar para desarrollo rápido
- **Performance**: Widgets eficientes, evitar rebuilds innecesarios
- **Mantenibilidad**: Código limpio y bien documentado
- **Escalabilidad**: Arquitectura preparada para crecimiento

## 🎨 Recursos Visuales
- **Iconos**: PNG para representación de género
- **Paleta**: Definida centralmente en AppColors
- **Fuentes**: Sistema por defecto de Material Design

Este contexto ayuda a Copilot a generar código consistente con la arquitectura y convenciones establecidas en el proyecto.
