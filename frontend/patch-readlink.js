const fs = require('fs');

function patchReadlinkError(err, p) {
  if (err && (err.code === 'EISDIR' || err.code === 'UNKNOWN')) {
    const newErr = new Error(`EINVAL: invalid argument, readlink '${p}'`);
    newErr.code = 'EINVAL';
    newErr.errno = -4071;
    newErr.syscall = 'readlink';
    newErr.path = p;
    return newErr;
  }
  return err;
}

const origReadlink = fs.readlink;
fs.readlink = function(path, options, callback) {
  if (typeof options === 'function') {
    callback = options;
    options = undefined;
  }
  origReadlink.call(fs, path, options, (err, linkString) => {
    if (err) {
      return callback(patchReadlinkError(err, path));
    }
    callback(null, linkString);
  });
};

const origReadlinkSync = fs.readlinkSync;
fs.readlinkSync = function(path, options) {
  try {
    return origReadlinkSync.call(fs, path, options);
  } catch (err) {
    throw patchReadlinkError(err, path);
  }
};

if (fs.promises && fs.promises.readlink) {
  const origPromisesReadlink = fs.promises.readlink;
  fs.promises.readlink = async function(path, options) {
    try {
      return await origPromisesReadlink.call(fs.promises, path, options);
    } catch (err) {
      throw patchReadlinkError(err, path);
    }
  };
}
