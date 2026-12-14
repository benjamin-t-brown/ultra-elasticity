cmake_minimum_required(VERSION 3.21)
project(ULTRAELASTICITY LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 23)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_EXPORT_COMPILE_COMMANDS ON)

# --- Locate or fetch sdl2w (main branch) ---
if(EXISTS "${CMAKE_SOURCE_DIR}/sdl2w/src/lib/Window.cpp")
  set(SDL2W_ROOT "${CMAKE_SOURCE_DIR}/sdl2w")
else()
  include(FetchContent)
  FetchContent_Declare(
    sdl2w_repo
    GIT_REPOSITORY https://github.com/benjamin-t-brown/sdl2w.git
    GIT_TAG main
    GIT_SHALLOW TRUE
  )
  FetchContent_MakeAvailable(sdl2w_repo)
  set(SDL2W_ROOT "${sdl2w_repo_SOURCE_DIR}")
endif()

set(SDL2W_STAGED_INCLUDE "${CMAKE_BINARY_DIR}/generated_include")
file(COPY "${SDL2W_ROOT}/src/lib/"
     DESTINATION "${SDL2W_STAGED_INCLUDE}/lib/sdl2w"
     FILES_MATCHING PATTERN "*.h")

set(SDL2W_SOURCES
  "${SDL2W_ROOT}/src/lib/Window.cpp"
  "${SDL2W_ROOT}/src/lib/Draw.cpp"
  "${SDL2W_ROOT}/src/lib/Logger.cpp"
  "${SDL2W_ROOT}/src/lib/Store.cpp"
  "${SDL2W_ROOT}/src/lib/AssetLoader.cpp"
  "${SDL2W_ROOT}/src/lib/Events.cpp"
  "${SDL2W_ROOT}/src/lib/Animation.cpp"
  "${SDL2W_ROOT}/src/lib/L10n.cpp"
  "${SDL2W_ROOT}/src/lib/Init.cpp"
  "${SDL2W_ROOT}/src/lib/EmscriptenHelpers.cpp"
)

add_library(sdl2w STATIC ${SDL2W_SOURCES})
target_include_directories(sdl2w
  PRIVATE "${SDL2W_ROOT}/src/lib"
  PUBLIC  "${SDL2W_STAGED_INCLUDE}"
)

# --- ULTRAELASTICITY executable ---
set(ULTRAELASTICITY_SOURCES
  src/main.cpp
  src/client/Render.cpp
  src/client/UiRenderer.cpp
  src/client/components/EndGameScreen.cpp
  src/client/components/InterLevelScreen.cpp
  src/game/Data.cpp
  src/game/State.cpp
  src/game/GameManager.cpp
  src/game/Physics.cpp
  src/game/updaters/CheckCollisions.cpp
  src/game/updaters/UpdateBackground.cpp
  src/game/updaters/UpdateEntities.cpp
  src/game/updaters/UpdatePlayer.cpp
  src/lib/hiscore/hiscore.cpp
)

add_executable(${PROJECT_NAME} ${ULTRAELASTICITY_SOURCES})
target_include_directories(${PROJECT_NAME} PRIVATE "${CMAKE_SOURCE_DIR}/src")
target_link_libraries(${PROJECT_NAME} PRIVATE sdl2w)

if(VITA)
  include("${VITASDK}/share/vita.cmake" REQUIRED)
  set(VITA_APP_NAME "Ultra Elasticity")
  set(VITA_TITLEID  "ULTRAEL01")
  set(VITA_VERSION  "01.00")

  target_compile_options(sdl2w PRIVATE -O2 -Wall -Wno-psabi)
  target_compile_options(${PROJECT_NAME} PRIVATE -O2 -Wall -Wno-psabi)

  target_link_libraries(${PROJECT_NAME} PRIVATE
    SDL2_image
    SDL2_ttf
    SDL2_mixer
    SDL2_gfx
    SDL2
    freetype
    harfbuzz
    freetype
    png
    jpeg
    webpdemux
    webp
    bz2
    vorbisfile
    vorbis
    ogg
    FLAC
    opusfile
    opus
    modplug
    xmp-lite
    z
    m
    pthread
    SceDisplay_stub
    SceCtrl_stub
    SceAudio_stub
    SceAudioIn_stub
    SceSysmodule_stub
    SceGxm_stub
    SceCommonDialog_stub
    SceAppMgr_stub
    SceTouch_stub
    SceHid_stub
    SceMotion_stub
    ScePower_stub
    SceIofilemgr_stub
  )

  vita_create_self(eboot.bin ${PROJECT_NAME})
  vita_create_vpk(${PROJECT_NAME}.vpk ${VITA_TITLEID} eboot.bin
    VERSION ${VITA_VERSION}
    NAME ${VITA_APP_NAME}
    FILE ${CMAKE_SOURCE_DIR}/src/assets assets
    FILE ${CMAKE_SOURCE_DIR}/src/sce_sys/icon0.png sce_sys/icon0.png
    FILE ${CMAKE_SOURCE_DIR}/src/sce_sys/pic0.png sce_sys/pic0.png
    FILE ${CMAKE_SOURCE_DIR}/src/sce_sys/livearea/contents/bg.png sce_sys/livearea/contents/bg.png
    FILE ${CMAKE_SOURCE_DIR}/src/sce_sys/livearea/contents/startup.png sce_sys/livearea/contents/startup.png
    FILE ${CMAKE_SOURCE_DIR}/src/sce_sys/livearea/contents/template.xml sce_sys/livearea/contents/template.xml
  )
elseif(EMSCRIPTEN)
  set(EMCC_PORT_FLAGS
    -sUSE_SDL=2
    -sUSE_SDL_IMAGE=2
    -sUSE_SDL_MIXER=2
    -sSDL2_MIXER_FORMATS=["ogg"]
    -sSDL2_IMAGE_FORMATS=["png"]
    -sUSE_SDL_TTF=2
    -sUSE_SDL_GFX=2
  )
  target_compile_options(sdl2w PRIVATE -Oz -Wall ${EMCC_PORT_FLAGS})
  target_compile_options(${PROJECT_NAME} PRIVATE -Oz -Wall ${EMCC_PORT_FLAGS})
  set_target_properties(${PROJECT_NAME} PROPERTIES
    SUFFIX ".js"
    RUNTIME_OUTPUT_DIRECTORY "${CMAKE_SOURCE_DIR}/web"
  )
  target_link_options(${PROJECT_NAME} PRIVATE
    ${EMCC_PORT_FLAGS}
    -sALLOW_MEMORY_GROWTH=1
    -sSAFE_HEAP=0
    -sASSERTIONS=1
    -sINITIAL_MEMORY=326565888
    -sENVIRONMENT=web
    -sDISABLE_EXCEPTION_CATCHING=0
    -lidbfs.js
    "-sEXPORTED_FUNCTIONS=['_main','_enableSound','_disableSound','_setVolume','_setKeyDown','_setKeyUp','_setKeyStatus','_sendEvent']"
    "-sEXPORTED_RUNTIME_METHODS=['ccall']"
    --preload-file "${CMAKE_SOURCE_DIR}/src/assets@/assets"
  )
elseif(WIN32)
  target_compile_options(sdl2w PRIVATE -O2 -Wall)
  target_compile_options(${PROJECT_NAME} PRIVATE -O0 -g -Wall -fno-omit-frame-pointer)
  target_link_libraries(${PROJECT_NAME} PRIVATE
    mingw32 SDL2main SDL2 SDL2_image SDL2_ttf SDL2_mixer SDL2_gfx
  )
  target_link_options(${PROJECT_NAME} PRIVATE -mconsole)
  add_custom_command(TARGET ${PROJECT_NAME} POST_BUILD
    COMMAND ${CMAKE_COMMAND} -E copy_directory
      "${CMAKE_SOURCE_DIR}/src/assets"
      "$<TARGET_FILE_DIR:${PROJECT_NAME}>/assets"
  )
elseif(APPLE)
  target_compile_options(sdl2w PRIVATE -O2 -Wall)
  target_compile_options(${PROJECT_NAME} PRIVATE -O0 -g -Wall)
  target_include_directories(sdl2w PRIVATE /opt/homebrew/include /usr/local/include)
  target_include_directories(${PROJECT_NAME} PRIVATE /opt/homebrew/include /usr/local/include)
  target_link_directories(${PROJECT_NAME} PRIVATE /opt/homebrew/lib /usr/local/lib)
  target_link_libraries(${PROJECT_NAME} PRIVATE
    SDL2main SDL2 SDL2_image SDL2_ttf SDL2_mixer SDL2_gfx
  )
  add_custom_command(TARGET ${PROJECT_NAME} POST_BUILD
    COMMAND ${CMAKE_COMMAND} -E copy_directory
      "${CMAKE_SOURCE_DIR}/src/assets"
      "$<TARGET_FILE_DIR:${PROJECT_NAME}>/assets"
  )
else()
  target_compile_options(sdl2w PRIVATE -O2 -Wall)
  target_compile_options(${PROJECT_NAME} PRIVATE -O0 -g -Wall)
  target_link_libraries(${PROJECT_NAME} PRIVATE
    SDL2main SDL2 SDL2_image SDL2_ttf SDL2_mixer SDL2_gfx
  )
  add_custom_command(TARGET ${PROJECT_NAME} POST_BUILD
    COMMAND ${CMAKE_COMMAND} -E copy_directory
      "${CMAKE_SOURCE_DIR}/src/assets"
      "$<TARGET_FILE_DIR:${PROJECT_NAME}>/assets"
  )
endif()

if(NOT VITA AND NOT EMSCRIPTEN)
  add_custom_target(run
    COMMAND $<TARGET_FILE:${PROJECT_NAME}>
    DEPENDS ${PROJECT_NAME}
    WORKING_DIRECTORY $<TARGET_FILE_DIR:${PROJECT_NAME}>
  )
endif()
